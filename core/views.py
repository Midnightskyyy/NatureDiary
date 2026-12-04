from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.db.models import Q
from django.core.paginator import Paginator
from .models import (
    Species, Category, Quiz, Question, Answer,
    Observation, Achievement, UserAchievement,
    Chat, Message, DiscussionPost, PointHistory,
    Collection, QuizResult, FriendRequest, Classification
)
from .forms import (
    ObservationForm, SpeciesCreateForm, DiscussionPostForm,
    ProfileEditForm, CustomUserCreationForm
)


def add_points(user, points, reason, observation=None, quiz=None):
    profile = user.profile
    profile.points += points
    profile.save()
    PointHistory.objects.create(
        user=user, points=points, reason=reason,
        related_observation=observation, related_quiz=quiz
    )
    check_achievements(user)


def check_achievements(user):
    profile = user.profile
    for ach in Achievement.objects.all():
        if profile.points >= ach.points_required:
            UserAchievement.objects.get_or_create(user=user, achievement=ach)


def update_species_observation_count(species):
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


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            if User.objects.filter(email=form.cleaned_data['email']).exists():
                form.add_error('email', 'Этот email уже зарегистрирован')
            else:
                user = form.save()
                login(request, user)
                messages.success(request, 'Регистрация прошла успешно!')
                return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/register.html', {'form': form})


def catalog(request):
    category_id = request.GET.get('category')
    sort = request.GET.get('sort', 'name')
    search_query = request.GET.get('q', '')

    species_list = Species.objects.all()

    if category_id:
        species_list = species_list.filter(category_id=category_id)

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
        species_list = species_list.order_by('-observation_count')
    elif sort == 'rare':
        species_list = species_list.order_by('observation_count')

    paginator = Paginator(species_list, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'core/catalog.html', {
        'categories': Category.objects.all(),
        'page_obj': page_obj,
        'species_list': page_obj.object_list,
        'selected_category': int(category_id) if category_id else None,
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
                post.parent_id = parent_id
            post.save()
            messages.success(request, 'Сообщение добавлено!')
            return redirect('species_detail', pk=species.pk)
    else:
        form = DiscussionPostForm()

    return render(request, 'core/species_detail.html', {
        'species': species,
        'observations': observations,
        'discussion_posts': discussion_posts,
        'form': form,
    })


@login_required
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
    paginator = Paginator(observations, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'core/diary.html', {'page_obj': page_obj})


@login_required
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
def create_species(request):
    if request.method == 'POST':
        form = SpeciesCreateForm(request.POST, request.FILES)
        if form.is_valid():
            species = form.save(commit=False)
            species.added_by = request.user
            species.save()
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
            species.continents.set(form.cleaned_data.get('continents', []))
            species.habitats.set(form.cleaned_data.get('habitats', []))
            species.countries.set(form.cleaned_data.get('countries', []))
            messages.success(request, f'Организм "{species.name}" создан!')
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
    achievements = Achievement.objects.all().order_by('points_required')
    user_achievements = list(user.achievements.values_list('achievement_id', flat=True))
    friends = user.profile.friends.all()
    observations_count = user.observations.count()

    friend_request_sent = False
    is_friend = False

    if not is_own_profile:
        if user.profile in request.user.profile.friends.all():
            is_friend = True
        elif FriendRequest.objects.filter(
            from_user=request.user, to_user=user,
            is_accepted=False, is_rejected=False
        ).exists():
            friend_request_sent = True

    return render(request, 'core/profile.html', {
        'profile_user': user,
        'achievements': achievements,
        'user_achievements': user_achievements,
        'friends': friends,
        'is_own_profile': is_own_profile,
        'observations_count': observations_count,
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
    return render(request, 'core/point_history.html', {
        'history': history,
        'total_points': total_points,
    })


@login_required
def friends_list(request):
    users = User.objects.exclude(id=request.user.id)
    my_friends = request.user.profile.friends.all()
    my_friend_ids = list(my_friends.values_list('user_id', flat=True))
    return render(request, 'core/friends.html', {
        'users': users,
        'my_friends': my_friends,
        'my_friend_ids': my_friend_ids,
    })


@login_required
def send_friend_request(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    if to_user == request.user:
        return redirect('friends_list')
    if to_user.profile in request.user.profile.friends.all():
        messages.info(request, 'Вы уже друзья')
        return redirect('user_profile', username=to_user.username)
    FriendRequest.objects.get_or_create(from_user=request.user, to_user=to_user)
    messages.success(request, f'Запрос в друзья отправлен {to_user.username}')
    return redirect('user_profile', username=to_user.username)


@login_required
def accept_friend_request(request, request_id):
    fr = get_object_or_404(FriendRequest, id=request_id, to_user=request.user)
    fr.is_accepted = True
    fr.save()
    request.user.profile.friends.add(fr.from_user.profile)
    fr.from_user.profile.friends.add(request.user.profile)
    messages.success(request, f'Вы теперь друзья с {fr.from_user.username}')
    return redirect('notifications')


@login_required
def reject_friend_request(request, request_id):
    fr = get_object_or_404(FriendRequest, id=request_id, to_user=request.user)
    fr.is_rejected = True
    fr.save()
    messages.info(request, 'Запрос отклонён')
    return redirect('notifications')


@login_required
def notifications(request):
    friend_requests = FriendRequest.objects.filter(
        to_user=request.user, is_accepted=False, is_rejected=False
    ).order_by('-created_at')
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
    user_achievements = list(request.user.achievements.values_list('achievement_id', flat=True))
    return render(request, 'core/achievements.html', {
        'achievements': all_achievements,
        'user_achievements': user_achievements,
    })


@login_required
def quiz_list(request):
    sort = request.GET.get('sort', 'title')
    passed = request.GET.get('passed', '')
    quizzes = Quiz.objects.all()

    if sort == 'title':
        quizzes = quizzes.order_by('title')
    elif sort == 'easy':
        quizzes = quizzes.order_by('difficulty')
    elif sort == 'hard':
        quizzes = quizzes.order_by('-difficulty')

    if passed == 'yes':
        quizzes = quizzes.filter(results__user=request.user).distinct()
    elif passed == 'no':
        quizzes = quizzes.exclude(results__user=request.user)

    quiz_data = []
    for quiz in quizzes:
        best = quiz.results.filter(user=request.user).order_by('-score').first()
        quiz_data.append({
            'quiz': quiz,
            'best': best.score if best else 0,
        })

    return render(request, 'core/quiz_list.html', {
        'quiz_data': quiz_data,
        'sort': sort,
        'passed': passed,
    })


@login_required
def quiz_detail(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = quiz.questions.all()

    if request.method == 'POST':
        score = 0
        total_questions = questions.count()
        review_data = []

        for question in questions:
            answer_id = request.POST.get(f'question_{question.id}')
            user_answer = None
            correct_answer = question.answers.filter(is_correct=True).first()

            if answer_id:
                try:
                    user_answer = Answer.objects.get(id=answer_id)
                    if user_answer.is_correct:
                        score += 1
                except Answer.DoesNotExist:
                    pass

            review_data.append({
                'question': question,
                'user_answer': user_answer,
                'correct_answer': correct_answer,
                'is_correct': user_answer is not None and user_answer.is_correct,
            })

        QuizResult.objects.create(
            user=request.user, quiz=quiz,
            score=score, max_score=total_questions
        )

        # Начисляем баллы только если >= 50% правильных
        percentage = (score / total_questions * 100) if total_questions > 0 else 0
        points_earned = score * 10 if percentage >= 50 else 0

        if points_earned > 0:
            add_points(request.user, points_earned, f'Пройден тест: {quiz.title}', quiz=quiz)

        return render(request, 'core/quiz_result.html', {
            'quiz': quiz,
            'score': score,
            'total': total_questions,
            'percentage': percentage,
            'points_earned': points_earned,
            'review_data': review_data,
        })

    return render(request, 'core/quiz_detail.html', {
        'quiz': quiz,
        'questions': questions,
    })


@login_required
def chat_view(request, user_id):
    friend = get_object_or_404(User, id=user_id)
    if friend == request.user:
        return redirect('chat_list')

    chat = Chat.objects.filter(participants=request.user).filter(participants=friend).first()
    if not chat:
        chat = Chat.objects.create()
        chat.participants.add(request.user, friend)

    if request.method == 'POST':
        text = request.POST.get('text')
        if text:
            Message.objects.create(chat=chat, sender=request.user, text=text)
            return redirect('chat_view', user_id=user_id)

    messages_list = chat.messages.all().order_by('sent_at')
    chat.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

    chats_data = []
    for c in request.user.chats.all():
        other = c.participants.exclude(id=request.user.id).first()
        unread = c.unread_count(request.user)
        last_msg = c.last_message()
        chats_data.append({
            'chat': c, 'other': other,
            'unread': unread, 'last_msg': last_msg,
        })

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
        unread = chat.unread_count(request.user)
        last_msg = chat.last_message()
        chats_data.append({
            'chat': chat, 'other': other,
            'unread': unread, 'last_msg': last_msg,
        })
    return render(request, 'core/chat_list.html', {'chats': chats_data})


def collections_list(request):
    collections = Collection.objects.all()
    return render(request, 'core/collections.html', {'collections': collections})


def collection_detail(request, pk):
    collection = get_object_or_404(Collection, pk=pk)
    species_list = collection.get_species()
    return render(request, 'core/catalog.html', {
        'species_list': species_list,
        'collection': collection,
        'categories': Category.objects.all(),
        'sort': 'name',
        'search_query': '',
    })