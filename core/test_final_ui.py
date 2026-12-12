from io import BytesIO
from tempfile import TemporaryDirectory

from PIL import Image
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils.timezone import localtime

from .models import Category, Species, DiscussionPost, Chat, Quiz, QuizResult, Collection
from .uploads import DiaryImageField


class FinalUI(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user('writer')
        cls.species = Species.objects.create(name='Липа', category=Category.objects.create(name='Деревья'))

    def setUp(self):
        self.client.force_login(self.user)

    def test_formats_and_size(self):
        field = DiaryImageField()
        self.assertEqual(field.limit, 20 * 1024 * 1024)
        for ext, fmt in field.formats.items():
            buf = BytesIO()
            Image.new('RGB', (3, 3)).save(buf, fmt)
            result = field.clean(SimpleUploadedFile('PHOTO' + ext.upper(), buf.getvalue()))
            if fmt == 'HEIF':
                self.assertEqual(result.name, 'PHOTO.jpg')
                self.assertEqual(Image.open(result).format, 'JPEG')
            if fmt == 'WEBP':
                webp = buf.getvalue()
        for name, data in [('x.heic', b'abc'), ('x.heif', webp), ('x.jpg', b'abc'), ('x.exe', buf.getvalue()), ('x.png', buf.getvalue()),
                           ('large.webp', webp.ljust(field.limit + 1, b' '))]:
            with self.assertRaises(ValidationError):
                field.clean(SimpleUploadedFile(name, data))
        field.clean(SimpleUploadedFile('ok.webp', webp.ljust(field.limit, b' ')))

    def test_heif_avatar_saved_as_jpeg(self):
        buf = BytesIO()
        Image.new("RGB", (32, 24), "green").save(buf, "HEIF")
        with TemporaryDirectory() as folder, self.settings(MEDIA_ROOT=folder, FILE_UPLOAD_MAX_MEMORY_SIZE=1):
            response = self.client.post(reverse("edit_profile"), {
                "username": self.user.username,
                "avatar": SimpleUploadedFile("camera.HEIC", buf.getvalue(), "image/heic"),
            })
            self.assertEqual(response.status_code, 302)
            self.user.profile.refresh_from_db()
            avatar = self.user.profile.avatar
            self.assertTrue(avatar.name.endswith(".jpg"))
            with Image.open(avatar.path) as photo:
                self.assertEqual(photo.format, "JPEG")
                self.assertEqual(photo.size, (32, 24))

    def test_forms_and_replies(self):
        post = DiscussionPost.objects.create(user=self.user, species=self.species, text='Тема')
        url = reverse('species_detail', args=[self.species.pk])
        for page in [url, reverse('create_species'), reverse('add_observation'), reverse('edit_profile')]:
            response = self.client.get(page)
            count = 2 if page == url else 1
            self.assertContains(response, DiaryImageField.hint, count=count)
            self.assertContains(response, 'accept=".jpg,.jpeg,.png,.webp,.heic,.heif"', count=count)
        response = self.client.post(url, {'parent_id': post.pk, 'text': 'Черновик',
                                        'photo': SimpleUploadedFile('wrong.png', b'bad')})
        self.assertContains(response, 'Файл повреждён')
        self.assertContains(response, 'Черновик', count=1)
        self.assertContains(response, 'aria-expanded="true"')
        self.assertEqual(DiscussionPost.objects.count(), 1)

    def test_times(self):
        other = User.objects.create_user('other')
        chat = Chat.objects.create()
        chat.participants.add(self.user, other)
        msg = chat.messages.create(sender=other, text='Привет')
        for path in [reverse('chat_list'), reverse('chat_view', args=[other.pk])]:
            self.assertContains(self.client.get(path), localtime(msg.sent_at).strftime('%d.%m.%Y, %H:%M'),
                                count=1 if path == reverse('chat_list') else 2)

    def follow_link(self, page, name, *args, contains=''):
        import re
        from html import unescape
        from urllib.parse import urlsplit
        path = reverse(name, args=args)
        urls = re.findall(r'<a\b[^>]*href="([^"]+)"', page.content.decode())
        return next(unescape(url) for url in urls if urlsplit(url).path == path and contains in url)

    def crumbs(self, page):
        import re
        from html import unescape
        self.assertContains(page, 'class="nd-breadcrumb"', count=1)
        nav = page.content.decode().split('class="nd-breadcrumb"')[1].split('</nav>')[0]
        return [(unescape(url), unescape(title)) for url, title in re.findall(r'<a href="([^"]+)">([^<]+)</a>', nav)]

    def test_independent_paths_and_direct_entry(self):
        paths = []
        for source, title in [('diary', 'Дневник'), ('home', 'Главная'), ('profile','Мой профиль')]:
            page = self.client.get(reverse(source))
            paths.append((self.follow_link(page, 'add_observation'), reverse(source), title))
        for url, back, title in paths:
            response = self.client.get(url)
            self.assertEqual(self.crumbs(response), [(back, title)])
            self.assertContains(response, f'href="{back}" class="nd-auth-footer-link"')
            self.assertEqual(self.crumbs(self.client.post(url, {})), [(back, title)])
        for suffix in ['', '?trail=invalid']:
            self.assertNotContains(self.client.get(reverse('add_observation')+suffix), 'class="nd-breadcrumb"')

    def test_catalogue_path_and_filters(self):
        source = reverse('catalog') + '?sort=rare&q=Липа'
        catalog = self.client.get(source)
        item = self.client.get(self.follow_link(catalog, 'species_detail', self.species.pk))
        form = self.client.get(self.follow_link(item, 'add_observation', contains='species='))
        steps = self.crumbs(form)
        self.assertEqual([title for url, title in steps], ['Каталог', 'Липа'])
        self.assertEqual(self.client.get(steps[0][0]).wsgi_request.GET['q'], 'Липа')
        self.assertEqual(self.client.get(steps[0][0]).wsgi_request.GET['sort'], 'rare')
        self.assertEqual(self.crumbs(self.client.get(steps[1][0])), steps[:1])
        self.assertEqual(str(form.context['form'].initial['species']), str(self.species.pk))
        create = self.client.get(self.follow_link(form, 'create_species'))
        self.assertEqual(self.crumbs(create)[-1][1], 'Добавить наблюдение')
        self.assertIn('species=', self.crumbs(create)[-1][0])

    def test_collection_path(self):
        group = Collection.objects.create(name='Лес', criterion_type='by_text', criterion_value='Липа')
        page = self.client.get(reverse('home'))
        for name, args in [('catalog', []), ('collections', []), ('collection_detail', [group.pk]),
                           ('species_detail', [self.species.pk])]:
            page = self.client.get(self.follow_link(page, name, *args))
        self.assertEqual([t for u,t in self.crumbs(page)], ['Каталог','Подборки','Лес'])

    def test_quiz_redirect_path(self):
        quiz = Quiz.objects.create(title='Листья')
        question = quiz.questions.create(text='Какое дерево?')
        answer = question.answers.create(text='Липа', is_correct=True)
        page = self.client.get(reverse('quiz_list') + '?sort=easy')
        path = self.follow_link(page, 'quiz_detail', quiz.pk)
        response = self.client.post(path, {'attempt':self.client.get(path).context['attempt'],
                                           f'question_{question.pk}':answer.pk}, follow=True)
        self.assertEqual([t for u,t in self.crumbs(response)], ['Тесты', 'Листья'])
        self.assertIn('sort=easy', self.crumbs(response)[0][0])

    def test_search_profile_and_chat_navigation(self):
        other = User.objects.create_user('друг')
        self.user.profile.friends.add(other.profile)
        page = self.client.get(reverse('search'), {'q': 'друг', 'type':'users'})
        profile = self.client.get(self.follow_link(page, 'user_profile', other.username))
        chat_url = self.follow_link(profile, 'chat_view', other.pk)
        chat = self.client.post(chat_url, {'text': 'Добрый день'}, follow=True)
        steps = self.crumbs(chat)
        self.assertEqual([t for u,t in steps], ['Результаты поиска', 'Профиль друг'])
        self.assertEqual(self.crumbs(self.client.get(steps[1][0])), steps[:1])

    def test_same_destination_from_menu_and_diary(self):
        home = self.client.get(reverse('home'))
        diary = self.client.get(self.follow_link(home, 'diary'))
        form = self.client.get(self.follow_link(diary, 'add_observation'))
        self.assertEqual([t for u,t in self.crumbs(form)], ['Дневник'])
        self.assertEqual(self.crumbs(self.client.get(self.follow_link(home, 'add_observation'))),
                         [(reverse('home'), 'Главная')])

    def test_section_changes_reset_history(self):
        page = self.client.get(reverse('home'))
        for name in ['profile', 'catalog', 'diary', 'quiz_list', 'notifications',
                     'chat_list', 'achievements', 'profile']:
            url = self.follow_link(page, name)
            self.assertEqual(url, reverse(name))
            page = self.client.get(url)
            self.assertNotContains(page, 'class="nd-breadcrumb"')
        edit = self.client.get(self.follow_link(page, 'edit_profile'))
        self.assertEqual(self.crumbs(edit), [(reverse('profile'), 'Мой профиль')])
        self.assertEqual(self.follow_link(edit, 'catalog'), reverse('catalog'))

    def test_old_trail_ignored_on_section_entry(self):
        from .navigation import link
        home = self.client.get(reverse('home'))
        old = link(home.wsgi_request, reverse('catalog'), [(reverse('profile'), 'Мой профиль')])
        page = self.client.get(old)
        self.assertNotContains(page, 'class="nd-breadcrumb"')
        item = self.client.get(self.follow_link(page, 'species_detail', self.species.pk))
        self.assertEqual(self.crumbs(item), [(reverse('catalog'), 'Каталог')])

    def test_chat_switch_is_not_nested(self):
        users = [User.objects.create_user(name) for name in ['anna', 'ivan']]
        for other in users:
            chat = Chat.objects.create()
            chat.participants.add(self.user, other)
        listing = self.client.get(reverse('chat_list'))
        first = self.client.get(self.follow_link(listing, 'chat_view', users[0].pk))
        second = self.client.get(self.follow_link(first, 'chat_view', users[1].pk))
        self.assertEqual(self.crumbs(second), [(reverse('chat_list'), 'Общение')])
