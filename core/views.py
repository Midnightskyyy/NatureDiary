from uuid import uuid4
from django.core import signing
from django.db import transaction
from django.http import HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.db.models import Exists, OuterRef, F, Prefetch
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.core.paginator import Paginator
from django.db.models import Q, Case, When, IntegerField

from .models import (
    Species, Category, Quiz, Question, Answer,
    Observation, Achievement, UserAchievement,
    Chat, Message, DiscussionPost, PointHistory,
    Collection, QuizResult, FriendRequest, Classification   
)
from .forms import (
    ObservationForm, SpeciesCreateForm, DiscussionPostForm,
    ProfileEditForm, CustomUserCreationForm, AreaForm
)


def add_points(user, points, reason, observation=None, quiz=None):
    type(user.profile).objects.filter(user=user).update(points=F('points') + points)
    user.profile.refresh_from_db()
    PointHistory.objects.create(user=user, points=points, reason=reason, related_observation=observation, related_quiz=quiz)
    check_achievements(user)


def check_achievements(user):
    counts = {'points': user.profile.points, 'observations': user.observations.count(),
              'quizzes': user.quiz_results.values('quiz_id').distinct().count(),
              'friends': user.profile.friends.count(), 'registration': 1}
    for ach in Achievement.objects.all():
        if counts[ach.criterion] >= (ach.points_required if ach.criterion == 'points' else ach.activity_required):
            UserAchievement.objects.get_or_create(user=user, achievement=ach)


def update_species_observation_count(species):
    species = Species.objects.select_for_update().get(pk=species.pk)
    species.observation_count = species.observations.count()
    species.save(update_fields=['observation_count'])


def home(request):
    total_species = Species.objects.count()
    total_users = User.objects.count()
    total_observations = Observation.objects.count()
    recent_species = Species.objects.order_by('-created_at')[:10]
    most_observed = Species.objects.order_by('-observation_count')[:10]
    least_observed = Species.objects.order_by('observation_count')[:10]
    return render(request, 'core/home.html', {
        'total_species': total_species,
        'total_users': total_users,
        'total_observations': total_observations,
        'recent_species': recent_species,
        'most_observed': most_observed,
        'least_observed': least_observed,
    })


def search(request):
    query = request.GET.get('q', '').strip()
    search_type = request.GET.get('type', 'species')
    if not query:
        return redirect('home')
    if search_type == 'users':
        results = User.objects.filter(username__icontains=query)
        return render(request, 'core/search_users.html', {'results': results, 'query': query})
    else:
        results = Species.objects.filter(
            Q(name__icontains=query) |
            Q(classification__kingdom__icontains=query) |
            Q(classification__phylum__icontains=query) |
            Q(classification__class_name__icontains=query) |
            Q(classification__order__icontains=query) |
            Q(classification__family__icontains=query) |
            Q(classification__genus__icontains=query) |
            Q(classification__species_name__icontains=query) |
            Q(continents__name__icontains=query) |
            Q(habitats__name__icontains=query) |
            Q(countries__name__icontains=query)
        ).distinct()
        return render(request, 'core/search_species.html', {'results': results, 'query': query})


@transaction.atomic
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            if User.objects.filter(email__iexact=form.cleaned_data['email']).exists():
                form.add_error('email', 'Этот email уже зарегистрирован')
            else:
                user = form.save()
                login(request, user)
                messages.success(request, 'Регистрация прошла успешно!')
                return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/register.html', {'form': form})


def catalog(request, collection=None):
    category_id = request.GET.get('category')
    category = None
    sort = request.GET.get('sort', 'name')
    search_query = request.GET.get('q', '')
    
    species_list = collection.get_species() if collection else Species.objects.all()
    
    area_form = AreaForm(request.GET)
    if area_form.is_valid():
        for key, selected in area_form.cleaned_data.items():
            if selected:
                species_list = species_list.filter(**{key + '__in': selected}).distinct()
    else:
        species_list = species_list.none()

    if category_id:
        if category_id.isascii() and category_id.isdigit() and len(category_id) < 19:
            category = Category.objects.filter(pk=category_id).first()
        species_list = species_list.filter(pk__in=category.members()) if category else species_list.none()
    
    if search_query:
        species_list = species_list.filter(
            Q(name__icontains=search_query) |
            Q(classification__kingdom__icontains=search_query) |
            Q(classification__phylum__icontains=search_query) |
            Q(classification__class_name__icontains=search_query) |
            Q(classification__order__icontains=search_query) |
            Q(classification__family__icontains=search_query) |
            Q(classification__genus__icontains=search_query) |
            Q(classification__species_name__icontains=search_query)
        ).distinct()
    
    if sort == 'name':
        species_list = species_list.order_by('name')
    elif sort == 'new':
        species_list = species_list.order_by('-created_at')
    elif sort == 'old':
        species_list = species_list.order_by('created_at')
    elif sort == 'common':
        species_list = species_list.order_by('rarity', 'name', 'pk')
    elif sort == 'rare':
        species_list = species_list.order_by('-rarity', 'name', 'pk')
    
    if request.user.is_authenticated:
        species_list = species_list.annotate(studied=Exists(Observation.objects.filter(
            user=request.user, species_id=OuterRef('pk'))))
    return render(request, 'core/catalog.html', {
        'categories': Category.objects.all(),
        'species_list': species_list,
        'selected_category': category.pk if category else None,
        'collection': collection,
        'area_form': area_form,
        'sort': sort,
        'search_query': search_query,
    })


def species_detail(request, pk):
    species = get_object_or_404(Species, pk=pk)
    observations = species.observations.all().order_by('-observed_at')
    discussion_posts = species.discussion_posts.filter(parent=None).order_by('-created_at')

    if request.method == 'POST' and request.user.is_authenticated:
        form = DiscussionPostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.species = species
            post.user = request.user
            parent_id = request.POST.get('parent_id')
            if parent_id:
                post.parent = get_object_or_404(DiscussionPost, species=species, pk=parent_id, parent=None)
            post.save()
            messages.success(request, 'Сообщение добавлено!')
            return redirect('species_detail', pk=species.pk)
    else:
        form = DiscussionPostForm()

    return render(request, 'core/species_detail.html', {
        'species': species,
        'observations': observations,
        'discussion_posts': discussion_posts,
        'studied': request.user.is_authenticated and observations.filter(user=request.user).exists(),
        'form': form,
    })


@login_required
@transaction.atomic
def add_observation(request):
    initial = {}
    species_id = request.GET.get('species')
    if species_id:
        initial['species'] = species_id
    if request.method == 'POST':
        form = ObservationForm(request.POST, request.FILES)
        if form.is_valid():
            observation = form.save(commit=False)
            observation.user = request.user
            observation.save()
            update_species_observation_count(observation.species)
            add_points(request.user, 15, f'Добавлено наблюдение: {observation.species.name}', observation=observation)
            if observation.publish_to_discussion:
                DiscussionPost.objects.create(
                    species=observation.species,
                    user=request.user,
                    text=observation.notes if observation.include_notes_in_discussion else '',
                    photo=observation.photo,
                    observation=observation,
                )
            messages.success(request, 'Наблюдение добавлено! +15 баллов.')
            return redirect('diary')
    else:
        form = ObservationForm(initial=initial)
    return render(request, 'core/add_observation.html', {'form': form})


@login_required
def diary(request):
    observations = request.user.observations.all().order_by('-observed_at')
    paginator = Paginator(observations, 1)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'core/diary.html', {'page_obj': page_obj})


@login_required
@transaction.atomic
def delete_observation(request, pk):
    observation = get_object_or_404(Observation, pk=pk, user=request.user)
    if request.method == 'POST':
        species = observation.species
        observation.delete()
        update_species_observation_count(species)
        add_points(request.user, -15, f'Удалено наблюдение: {species.name}')
        messages.success(request, 'Наблюдение удалено. -15 баллов.')
        return redirect('diary')
    return render(request, 'core/delete_observation.html', {'observation': observation})


@login_required
@transaction.atomic
def create_species(request):
    if request.method == 'POST':
        form = SpeciesCreateForm(request.POST, request.FILES)
        if form.is_valid():
            species = form.save(commit=False)
            species.added_by = request.user
            species.save()
            # Вручную создаём классификацию
            from .models import Classification
            Classification.objects.update_or_create(
                species=species,
                defaults={
                    'kingdom': form.cleaned_data.get('kingdom', ''),
                    'phylum': form.cleaned_data.get('phylum', ''),
                    'class_name': form.cleaned_data.get('class_name', ''),
                    'order': form.cleaned_data.get('order', ''),
                    'family': form.cleaned_data.get('family', ''),
                    'genus': form.cleaned_data.get('genus', ''),
                    'species_name': form.cleaned_data.get('species_name', ''),
                }
            )
            # Сохраняем ареал
            species.continents.set(form.cleaned_data.get('continents', []))
            species.habitats.set(form.cleaned_data.get('habitats', []))
            species.countries.set(form.cleaned_data.get('countries', []))
            add_points(request.user, 10, f'Добавлен вид: {species.name}')
            messages.success(request, f'+10 баллов. Организм "{species.name}" создан!')
            return redirect('species_detail', pk=species.pk)
    else:
        form = SpeciesCreateForm()
    return render(request, 'core/create_species.html', {'form': form})

@login_required
def profile_view(request, username=None):
    if username:
        user = get_object_or_404(User, username=username)
    else:
        user = request.user
    is_own_profile = (user == request.user)
    achievements = user.achievements.all()
    friends = user.profile.friends.all()
    observations_count = user.observations.count()
    friend_request_sent = False
    is_friend = False
    if not is_own_profile:
        if request.user.profile.friends.filter(pk=user.profile.pk).exists():
            is_friend = True
        elif FriendRequest.objects.filter(from_user=request.user, to_user=user, is_accepted=False, is_rejected=False).exists():
            friend_request_sent = True
    return render(request, 'core/profile.html', {
        'profile_user': user,
        'achievements': achievements,
        'friends': friends,
        'is_own_profile': is_own_profile,
        'observations_count': observations_count,
        'contributions': Species.objects.filter(added_by=user).order_by('name'),
        'is_friend': is_friend,
        'friend_request_sent': friend_request_sent,
    })


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлён!')
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user.profile)
    return render(request, 'core/edit_profile.html', {'form': form})


@login_required
def point_history(request):
    history = request.user.point_history.all()
    total_points = request.user.profile.points
    return render(request, 'core/point_history.html', {'history': history, 'total_points': total_points})


@login_required
def friends_list(request):
    return redirect('profile')


@login_required
@require_POST
def send_friend_request(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    if to_user == request.user:
        return redirect('profile')
    if to_user.profile in request.user.profile.friends.all():
        messages.info(request, 'Вы уже друзья')
        return redirect('user_profile', username=to_user.username)
    FriendRequest.objects.update_or_create(from_user=request.user, to_user=to_user, defaults={"is_rejected": False, "is_accepted": False})
    messages.success(request, f'Запрос в друзья отправлен {to_user.username}')
    return redirect('user_profile', username=to_user.username)


@login_required
@transaction.atomic
@require_POST
def accept_friend_request(request, request_id):
    fr = get_object_or_404(FriendRequest.objects.select_for_update(), id=request_id, to_user=request.user, is_accepted=False, is_rejected=False)
    fr.is_accepted = True
    fr.save()
    request.user.profile.friends.add(fr.from_user.profile)
    fr.from_user.profile.friends.add(request.user.profile)
    check_achievements(request.user)
    check_achievements(fr.from_user)
    messages.success(request, f'Вы теперь друзья с {fr.from_user.username}')
    return redirect('notifications')


@login_required
@require_POST
@transaction.atomic
def reject_friend_request(request, request_id):
    fr = get_object_or_404(FriendRequest.objects.select_for_update(), id=request_id, to_user=request.user, is_accepted=False, is_rejected=False)
    fr.is_rejected = True
    fr.save()
    messages.info(request, 'Запрос отклонён')
    return redirect('notifications')


@login_required
def notifications(request):
    # Запросы в друзья
    friend_requests = FriendRequest.objects.filter(
        to_user=request.user, is_accepted=False, is_rejected=False
    ).order_by('-created_at')

    # Ответы на мои сообщения в обсуждениях
    replies = DiscussionPost.objects.filter(
        parent__user=request.user
    ).exclude(user=request.user).order_by('-created_at')

    return render(request, 'core/notifications.html', {
        'friend_requests': friend_requests,
        'replies': replies,
    })

def achievements_page(request):
    if not request.user.is_authenticated:
        return render(request, 'core/need_auth.html')
    all_achievements = Achievement.objects.all().order_by('points_required')
    user_achievements = request.user.achievements.values_list('achievement_id', flat=True)
    return render(request, 'core/achievements.html', {'achievements': all_achievements, 'user_achievements': user_achievements})


@login_required
def quiz_list(request):
    sort = request.GET.get('sort', 'title')
    passed = request.GET.get('passed', '')
    quizzes = Quiz.objects.all()

    # Логическая сортировка по сложности (easy -> medium -> hard), а не по алфавиту
    difficulty_order = Case(
        *(When(difficulty=code, then=index) for index, (code, _) in enumerate(Quiz.DIFFICULTY_CHOICES)),
        default=3,
        output_field=IntegerField(),
    )

    if sort == 'title':
        quizzes = quizzes.order_by('title')
    elif sort == 'easy':
        quizzes = quizzes.order_by(difficulty_order)
    elif sort == 'hard':
        quizzes = quizzes.order_by(difficulty_order.desc())

    if passed == 'yes':
        quizzes = quizzes.filter(results__user=request.user).distinct()
    elif passed == 'no':
        quizzes = quizzes.exclude(results__user=request.user)

    quiz_data = []
    for quiz in quizzes:
        best = quiz.results.filter(user=request.user).order_by('-score').first()
        quiz_data.append({'quiz': quiz, 'best': best.score if best else 0})

    return render(request, 'core/quiz_list.html', {
        'quiz_data': quiz_data,
        'sort': sort,
        'passed': passed,
    })

@login_required
@transaction.atomic
def quiz_detail(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = quiz.questions.order_by('pk').prefetch_related(Prefetch('answers', queryset=Answer.objects.order_by('pk')))
    if request.method == 'POST':
        token = request.POST.get('attempt')
        attempt = None
        if token:
            try:
                owner, quiz_id, attempt = signing.loads(token, salt='quiz-attempt')
            except signing.BadSignature:
                return HttpResponseBadRequest('Откройте тест заново.')
            if (owner, quiz_id) != (request.user.pk, quiz.pk):
                return HttpResponseBadRequest('Откройте тест заново.')
        score = 0
        total_questions = questions.count()
        for question in questions:
            answer_id = request.POST.get(f'question_{question.id}')
            answer = next((a for a in question.answers.all() if str(a.pk) == answer_id), None)
            if answer is None:
                return HttpResponseBadRequest('Выберите один из предложенных ответов для каждого вопроса.')
            score += int(answer.is_correct)
        if not total_questions:
            return HttpResponseBadRequest('Вопросы ещё не добавлены.')
        values = dict(user=request.user, quiz=quiz, score=score, max_score=total_questions)
        if attempt:
            result, created = QuizResult.objects.get_or_create(attempt=attempt, defaults=values)
            if not created:
                return redirect('quiz_result', pk=result.pk)
        else:
            result = QuizResult.objects.create(**values)
        
        earned_points = score * 10  # НОВОЕ: реально начисленные баллы
        add_points(request.user, earned_points, f'Пройден тест: {quiz.title}', quiz=quiz)
        
        return redirect('quiz_result', pk=result.pk)
    token = signing.dumps([request.user.pk, quiz.pk, str(uuid4())], salt='quiz-attempt')
    return render(request, 'core/quiz_detail.html', {'quiz': quiz, 'questions': questions, 'attempt': token})

@login_required
def quiz_result(request, pk):
    result = get_object_or_404(QuizResult, pk=pk, user=request.user)
    return render(request, 'core/quiz_result.html', {
        'quiz': result.quiz, 'score': result.score, 'total': result.max_score,
        'earned_points': result.score * 10,
    })


@login_required
@transaction.atomic
def chat_view(request, user_id):
    friend = get_object_or_404(User, id=user_id)
    if friend == request.user:
        return redirect('chat_list')

    list(User.objects.select_for_update().filter(pk__in=[request.user.pk, friend.pk]).order_by('pk'))
    chat = Chat.objects.filter(participants=request.user).filter(participants=friend).first()
    if not chat:
        if not request.user.profile.friends.filter(user=friend).exists():
            return redirect('chat_list')
        chat = Chat.objects.create()
        chat.participants.add(request.user, friend)

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            Message.objects.create(chat=chat, sender=request.user, text=text)
            return redirect('chat_view', user_id=user_id)

    messages_list = chat.messages.all().order_by('sent_at')
    chat.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

    # Список всех чатов для левой панели
    chats_data = []
    for c in request.user.chats.all():
        other = c.participants.exclude(id=request.user.id).first()
        if other is None:
            continue
        unread = c.unread_count(request.user)
        last_msg = c.last_message()
        chats_data.append({'chat': c, 'other': other, 'unread': unread, 'last_msg': last_msg})

    return render(request, 'core/chat.html', {
        'friend': friend,
        'chat': chat,
        'messages_list': messages_list,
        'chats_data': chats_data,
    })

@login_required
def chat_list(request):
    chats_data = []
    for chat in request.user.chats.all():
        other = chat.participants.exclude(id=request.user.id).first()
        if other is None:
            continue
        unread = chat.unread_count(request.user)
        last_msg = chat.last_message()
        chats_data.append({'chat': chat, 'other': other, 'unread': unread, 'last_msg': last_msg})
    return render(request, 'core/chat_list.html', {'chats': chats_data, 'friends': request.user.profile.friends.select_related('user').order_by('user__username')})


def collections_list(request):
    collections = Collection.objects.all()
    return render(request, 'core/collections.html', {'collections': collections})


def collection_detail(request, pk):
    collection = get_object_or_404(Collection, pk=pk)
    return catalog(request, collection=collection)
