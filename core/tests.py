from io import BytesIO
from tempfile import TemporaryDirectory

from PIL import Image
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from core.models import (Category, Chat, Collection, Country, FriendRequest, Observation,
                         Quiz, QuizResult, Species)
from seed_data import seed


class DiaryScenarios(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.user = User.objects.create_user("reader", password="Pine!8052-paper")
        cls.friend = User.objects.create_user("birder")

    def setUp(self):
        self.client.force_login(self.user)

    def test_registration_login_and_profile(self):
        self.client.logout()
        fields = dict(username="traveller", email="t@example.org", password1="Dawn!5882rocks",
                      password2="Dawn!5882rocks")
        self.assertRedirects(self.client.post(reverse("register"), fields), reverse("home"))
        new = User.objects.get(username="traveller")
        self.assertEqual(list(new.achievements.values_list("achievement__name", flat=True)), ["Новичок"])
        self.assertEqual(new.profile.points, 0)
        self.client.post(reverse("logout"))
        self.assertRedirects(self.client.post(reverse("login"), dict(username="traveller",
                             password=fields["password1"])), reverse("home"))
        self.assertContains(self.client.get(reverse("profile")), "Новичок")
        image = BytesIO()
        Image.new("RGB", (4, 4)).save(image, "PNG")
        with TemporaryDirectory() as folder, self.settings(MEDIA_ROOT=folder):
            result = self.client.post(reverse("edit_profile"), dict(username="traveller2",
                avatar=SimpleUploadedFile("avatar.png", image.getvalue(), "image/png")))
            self.assertRedirects(result, reverse("profile"))
            new.refresh_from_db()
            self.assertEqual(new.username, "traveller2")
            self.assertTrue(new.profile.avatar.storage.exists(new.profile.avatar.name))

    def test_catalogue_and_collections(self):
        root = Category.objects.get(name="Животные")
        root_types = set(self.client.get(reverse("catalog"), {"category": root.pk}).context[
            "species_list"].values_list("category__name", flat=True))
        self.assertTrue({"Насекомые", "Птицы", "Рыбы", "Млекопитающие"} <= root_types)
        self.assertNotIn("Растения", root_types)
        group = Collection.objects.get(name="Очень редкие виды")
        wanted = list(Species.objects.filter(rarity__gte=7).order_by("-rarity","name","pk"))
        response = self.client.get(reverse("collection_detail", args=[group.pk]), {"sort":"rare"})
        self.assertEqual(list(response.context["species_list"]), wanted)
        self.assertNotContains(response, 'name="class_name"')
        for sort, descending in [("rare", True), ("common", False)]:
            values = list(self.client.get(reverse("catalog"), {"sort":sort}).context[
                "species_list"].values_list("rarity", flat=True))
            self.assertEqual(values, sorted(values, reverse=descending))
        self.assertGreaterEqual(Country.objects.count(), 100)
        self.assertFalse(Country.objects.filter(species=None).exists())
        countries = Country.objects.filter(name__in=["Китай", "Польша"])
        qs = self.client.get(reverse("catalog"), {"countries": [c.pk for c in countries]}).context["species_list"]
        self.assertEqual(set(qs), set(Species.objects.filter(countries__in=countries)))

    def test_diary_contribution_photo_and_comment(self):
        ids = list(Country.objects.order_by("pk").values_list("pk", flat=True)[:2])
        response = self.client.post(reverse("create_species"), dict(name="Полевой вид",
            category=Category.objects.get(name="Птицы").pk, rarity=3, countries=ids))
        species = Species.objects.get(added_by=self.user)
        self.assertRedirects(response, reverse("species_detail", args=[species.pk]))
        self.assertEqual(species.countries.count(), 2)
        self.assertContains(self.client.get(reverse("profile")), species.name)
        pic = BytesIO()
        Image.new("RGB", (4,4)).save(pic, "PNG")
        with TemporaryDirectory() as folder, self.settings(MEDIA_ROOT=folder):
            result = self.client.post(reverse("add_observation"), dict(species=species.pk,
                location="Сад", photo=SimpleUploadedFile("leaf.png", pic.getvalue(), "image/png")))
            self.assertRedirects(result, reverse("diary"))
            obs = Observation.objects.get(user=self.user)
            self.assertTrue(obs.photo.storage.exists(obs.photo.name))
            page = reverse("species_detail", args=[species.pk])
            self.assertContains(self.client.get(page), "Изучен")
            self.assertRedirects(self.client.post(page, {"text":"Встречен у реки"}), page)
            self.assertContains(self.client.get(page), "Встречен у реки")
            self.assertTrue(self.user.achievements.filter(achievement__name="Первый след").exists())
            self.user.profile.refresh_from_db()
            self.assertEqual(self.user.profile.points, 25)
            self.assertRedirects(self.client.post(reverse("delete_observation",args=[obs.pk])), reverse("diary"))
            self.assertContains(self.client.get(page), "Не изучен")

    def test_quizzes_and_awards(self):
        quizzes = Quiz.objects.order_by("pk")
        self.assertEqual(quizzes.values("difficulty").distinct().order_by().count(), 5)
        self.assertGreater(len({q.questions.count() for q in quizzes}), 1)
        total = 0
        for quiz in quizzes:
            url = reverse("quiz_detail", args=[quiz.pk])
            answers = {f"question_{q.pk}":q.answers.get(is_correct=True).pk for q in quiz.questions.all()}
            size = len(answers)
            answers["attempt"] = self.client.get(url).context["attempt"]
            invalid = dict(answers)
            invalid[next(iter(invalid))] = "нет"
            self.assertEqual(self.client.post(url, invalid).status_code, 400)
            wrong = dict(answers)
            keys = list(answers)
            wrong[keys[0]] = answers[keys[1]]
            self.assertEqual(self.client.post(url, wrong).status_code, 400)
            response = self.client.post(url, answers, follow=True)
            self.client.post(url, answers)
            self.assertContains(response, f"{size} / {size}")
            total += 10 * size
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.points, total)
        self.assertEqual(QuizResult.objects.count(), quizzes.count())
        self.assertTrue(self.user.achievements.filter(achievement__name="Кругозор").exists())

    def test_friend_and_chat(self):
        page = reverse("chat_view", args=[self.friend.pk])
        self.assertRedirects(self.client.get(page), reverse("chat_list"))
        self.assertFalse(Chat.objects.exists())
        self.client.post(reverse("send_friend_request", args=[self.friend.pk]))
        self.client.force_login(self.friend)
        self.client.post(reverse("accept_friend_request", args=[FriendRequest.objects.get().pk]))
        for person in (self.friend, self.user):
            self.assertTrue(person.achievements.filter(achievement__name="Единомышленники").exists())
        self.assertContains(self.client.get(reverse("chat_list")), self.user.username)
        self.client.force_login(self.user)
        self.assertContains(self.client.get(page), self.friend.username)
        self.assertRedirects(self.client.post(page, {"text":"Видела снегиря"}), page)
        self.client.force_login(self.friend)
        self.assertContains(self.client.get(reverse("chat_view", args=[self.user.pk])), "Видела снегиря")
        self.assertEqual(Chat.objects.count(), 1)
