from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Chat, Message
from .models import (
    Species, Category, Quiz, Question, Answer,
    Observation, Achievement, UserAchievement
)
from .forms import ObservationForm


# Вспомогательная функция для выдачи достижений
def check_achievements(user):
    profile = user.profile
    all_achievements = Achievement.objects.all()
    for ach in all_achievements:
        if profile.points >= ach.points_required:
            UserAchievement.objects.get_or_create(user=user, achievement=ach)


# 1. Главная страница
def home(request):
    total_species = Species.objects.count()
    total_observations = Observation.objects.count()
    recent_species = Species.objects.order_by('-created_at')[:5]
    return render(request, 'core/home.html', {
        'total_species': total_species,
        'total_observations': total_observations,
        'recent_species': recent_species
    })


# 2. Каталог с фильтрацией
def catalog(request):
    category_id = request.GET.get('category')
    categories = Category.objects.all()

    if category_id:
        species_list = Species.objects.filter(category_id=category_id)
    else:
        species_list = Species.objects.all()

    return render(request, 'core/catalog.html', {
        'categories': categories,
        'species_list': species_list,
        'selected_category': int(category_id) if category_id else None
    })


# 3. Страница отдельного объекта
def species_detail(request, pk):
    species = get_object_or_404(Species, pk=pk)
    observations = species.observations.all()

    return render(request, 'core/species_detail.html', {
        'species': species,
        'observations': observations
    })


# 4. Список тестов
def quiz_list(request):
    quizzes = Quiz.objects.all()
    return render(request, 'core/quiz_list.html', {'quizzes': quizzes})


# 5. Прохождение теста
def quiz_detail(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = quiz.questions.all()

    if request.method == 'POST':
        score = 0
        total_questions = questions.count()

        for question in questions:
            answer_id = request.POST.get(f'question_{question.id}')
            if answer_id:
                answer = Answer.objects.get(id=answer_id)
                if answer.is_correct:
                    score += 1

        if request.user.is_authenticated:
            profile = request.user.profile
            profile.points += score * 10
            profile.save()
            check_achievements(request.user)  # Проверяем достижения

        return render(request, 'core/quiz_result.html', {
            'quiz': quiz,
            'score': score,
            'total': total_questions
        })

    return render(request, 'core/quiz_detail.html', {
        'quiz': quiz,
        'questions': questions
    })


# 6. Добавление наблюдения
@login_required
def add_observation(request):
    if request.method == 'POST':
        form = ObservationForm(request.POST, request.FILES)
        if form.is_valid():
            observation = form.save(commit=False)
            observation.user = request.user
            observation.save()

            profile = request.user.profile
            profile.points += 15
            profile.save()
            check_achievements(request.user)  # Проверяем достижения

            messages.success(request, 'Наблюдение успешно добавлено! Вы получили 15 баллов.')
            return redirect('species_detail', pk=observation.species.pk)
    else:
        form = ObservationForm()

    return render(request, 'core/add_observation.html', {'form': form})


# 7. Список друзей и добавление
@login_required
def friends_list(request):
    users = User.objects.exclude(id=request.user.id)
    my_friends = request.user.profile.friends.all()
    return render(request, 'core/friends.html', {'users': users, 'my_friends': my_friends})


@login_required
def add_friend(request, user_id):
    friend = get_object_or_404(User, id=user_id)
    if friend != request.user:
        request.user.profile.friends.add(friend.profile)
    return redirect('friends_list')


# 8. Страница достижений
@login_required
def achievements_page(request):
    all_achievements = Achievement.objects.all().order_by('points_required')
    user_achievements = request.user.achievements.values_list('achievement_id', flat=True)
    return render(request, 'core/achievements.html', {
        'achievements': all_achievements,
        'user_achievements': user_achievements
    })


@login_required
def chat_view(request, user_id):
    friend = get_object_or_404(User, id=user_id)

    # Нельзя открыть чат с самим собой
    if friend == request.user:
        return redirect('friends_list')

    # Ищем существующий чат между двумя пользователями
    # (упрощенная логика: ищем чат, где есть оба участника)
    chat = Chat.objects.filter(participants=request.user).filter(participants=friend).first()

    # Если чата нет, создаем новый
    if not chat:
        chat = Chat.objects.create()
        chat.participants.add(request.user, friend)

    # Обработка отправки сообщения
    if request.method == 'POST':
        text = request.POST.get('text')
        if text:
            Message.objects.create(chat=chat, sender=request.user, text=text)
            return redirect('chat_view', user_id=user_id)

    messages_list = chat.messages.all().order_by('sent_at')

    return render(request, 'core/chat.html', {
        'friend': friend,
        'chat': chat,
        'messages_list': messages_list
    })