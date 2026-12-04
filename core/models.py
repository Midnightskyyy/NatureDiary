from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    points = models.IntegerField(default=0)
    friends = models.ManyToManyField('self', blank=True, symmetrical=False)

    def __str__(self):
        return f"Профиль {self.user.username}"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
        for badge in Achievement.objects.filter(criterion='registration'):
            UserAchievement.objects.get_or_create(user=instance, achievement=badge)


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='subcategories')

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name

    def members(self):
        ids = {self.pk}
        pending = ids
        while pending:
            pending = set(Category.objects.filter(parent_id__in=pending).values_list('pk', flat=True)) - ids
            ids.update(pending)
        return Species.objects.filter(Q(category_id__in=ids) | Q(classification__kingdom=self.name))


class Continent(models.Model):
    name = models.CharField(max_length=100, unique=True)
    class Meta:
        verbose_name = "Континент"
        verbose_name_plural = "Континенты"
    def __str__(self):
        return self.name


class Habitat(models.Model):
    name = models.CharField(max_length=100, unique=True)
    class Meta:
        verbose_name = "Среда обитания"
        verbose_name_plural = "Среды обитания"
    def __str__(self):
        return self.name


class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    class Meta:
        verbose_name = "Страна"
        verbose_name_plural = "Страны"
    def __str__(self):
        return self.name


class Classification(models.Model):
    species = models.OneToOneField('Species', on_delete=models.CASCADE, related_name='classification')
    kingdom = models.CharField(max_length=100, blank=True, verbose_name="Царство")
    phylum = models.CharField(max_length=100, blank=True, verbose_name="Тип/Отдел")
    class_name = models.CharField(max_length=100, blank=True, verbose_name="Класс")
    order = models.CharField(max_length=100, blank=True, verbose_name="Отряд/Порядок")
    family = models.CharField(max_length=100, blank=True, verbose_name="Семейство")
    genus = models.CharField(max_length=100, blank=True, verbose_name="Род")
    species_name = models.CharField(max_length=100, blank=True, verbose_name="Вид")

    class Meta:
        verbose_name = "Классификация"
        verbose_name_plural = "Классификации"

    def __str__(self):
        return f"Классификация {self.species.name}"

    def as_string(self):
        parts = [self.kingdom, self.phylum, self.class_name, self.order, self.family, self.genus, self.species_name]
        return " \\ ".join([p for p in parts if p])


class Species(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='species')
    source_url = models.URLField(blank=True, max_length=500)
    short_description = models.TextField(blank=True, verbose_name="Краткое описание")
    full_description = models.TextField(blank=True, verbose_name="Подробное описание")
    image = models.ImageField(upload_to='species/', null=True, blank=True)
    rarity = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)], verbose_name="Редкость (0-10)")
    created_at = models.DateTimeField(auto_now_add=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    continents = models.ManyToManyField(Continent, blank=True, related_name='species')
    habitats = models.ManyToManyField(Habitat, blank=True, related_name='species')
    countries = models.ManyToManyField(Country, blank=True, related_name='species')

    observation_count = models.IntegerField(default=0, verbose_name="Количество наблюдений")

    class Meta:
        verbose_name = "Вид"
        verbose_name_plural = "Виды"

    def __str__(self):
        return self.name


class Observation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='observations')
    species = models.ForeignKey(Species, on_delete=models.CASCADE, related_name='observations')
    photo = models.ImageField(upload_to='observations/', null=True, blank=True)
    location = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    observed_at = models.DateTimeField(auto_now_add=True)
    publish_to_discussion = models.BooleanField(default=False)
    include_notes_in_discussion = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Наблюдение"
        verbose_name_plural = "Наблюдения"

    def __str__(self):
        return f"{self.user.username} видел {self.species.name}"


class DiscussionPost(models.Model):
    notification_seen = models.BooleanField(default=False)
    species = models.ForeignKey(Species, on_delete=models.CASCADE, related_name='discussion_posts')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='discussion_posts')
    text = models.TextField(blank=True)
    photo = models.ImageField(upload_to='discussions/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    observation = models.ForeignKey(Observation, on_delete=models.SET_NULL, null=True, blank=True, related_name='discussion_posts')

    class Meta:
        verbose_name = "Сообщение обсуждения"
        verbose_name_plural = "Сообщения обсуждения"
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username} о {self.species.name}"


class Quiz(models.Model):
    DIFFICULTY_CHOICES = [('intro', '1 · Начальный'), ('easy', '2 · Базовый'), ('medium', '3 · Средний'), ('hard', '4 · Продвинутый'), ('expert', '5 · Экспертный')]
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='quizzes/', null=True, blank=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')

    def __str__(self):
        return self.title


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.CharField(max_length=500)
    image = models.ImageField(upload_to='questions/', null=True, blank=True)

    def __str__(self):
        return self.text


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class QuizResult(models.Model):
    attempt = models.UUIDField(null=True, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_results')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='results')
    score = models.IntegerField(default=0)
    max_score = models.IntegerField(default=0)
    passed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Результат теста"
        verbose_name_plural = "Результаты тестов"
        ordering = ['-passed_at']

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}: {self.score}/{self.max_score}"


class Achievement(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    icon = models.CharField(max_length=50, default='🏆')
    criterion = models.CharField(max_length=16, default='points', choices=[
        ('points', 'Баллы'), ('registration', 'Регистрация'), ('observations', 'Наблюдения'),
        ('quizzes', 'Разные тесты'), ('friends', 'Друзья')])
    activity_required = models.PositiveIntegerField(default=1)
    points_required = models.IntegerField(default=0)

    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'achievement')

    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"


class PointHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='point_history')
    points = models.IntegerField()
    reason = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    related_observation = models.ForeignKey(Observation, on_delete=models.SET_NULL, null=True, blank=True)
    related_quiz = models.ForeignKey(Quiz, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = "История баллов"
        verbose_name_plural = "История баллов"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.points} ({self.reason})"


class Collection(models.Model):
    CRITERION_CHOICES = [
        ('category', 'Категория и подкатегории'),
        ('habitat', 'Среда обитания'), ('continent', 'Континент'),
        ('by_text', 'По тексту (название, классификация, ареал)'),
        ('by_rarity', 'По редкости (минимальное значение)'),
    ]
    name = models.CharField(max_length=200)
    description = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to='collections/', null=True, blank=True)
    criterion_type = models.CharField(max_length=20, choices=CRITERION_CHOICES, default='by_text')
    criterion_value = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Подборка"
        verbose_name_plural = "Подборки"

    def __str__(self):
        return self.name

    def get_species(self):
        """
        Возвращает QuerySet видов, подходящих под критерий подборки.
        Поиск идёт по ВСЕМ текстовым полям: название, категория,
        все поля классификации, все поля ареала (континенты, среды, страны).
        Дубликаты исключаются через .distinct().
        """
        value = self.criterion_value.strip()
        if not value:
            return Species.objects.none()

        if self.criterion_type == 'category':
            category = Category.objects.filter(name=value).first()
            return category.members() if category else Species.objects.none()
        if self.criterion_type == 'habitat':
            return Species.objects.filter(habitats__name=value)
        if self.criterion_type == 'continent':
            return Species.objects.filter(continents__name=value)
        if self.criterion_type == 'by_text':
            return Species.objects.filter(
                Q(name__icontains=value) |
                Q(category__name__icontains=value) |
                Q(classification__kingdom__icontains=value) |
                Q(classification__phylum__icontains=value) |
                Q(classification__class_name__icontains=value) |
                Q(classification__order__icontains=value) |
                Q(classification__family__icontains=value) |
                Q(classification__genus__icontains=value) |
                Q(classification__species_name__icontains=value) |
                Q(continents__name__icontains=value) |
                Q(habitats__name__icontains=value) |
                Q(countries__name__icontains=value)
            ).distinct()

        elif self.criterion_type == 'by_rarity':
            try:
                rarity_value = int(value)
                return Species.objects.filter(rarity__gte=rarity_value).distinct()
            except ValueError:
                return Species.objects.none()

        return Species.objects.none()
    
class Chat(models.Model):
    participants = models.ManyToManyField(User, related_name='chats')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Чат #{self.id}"

    def last_message(self):
        return self.messages.order_by('-sent_at').first()

    def unread_count(self, user):
        return self.messages.filter(is_read=False).exclude(sender=user).count()


class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['sent_at']

    def __str__(self):
        return f"Сообщение от {self.sender.username}"


class FriendRequest(models.Model):
    notification_seen = models.BooleanField(default=False)
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_friend_requests')
    to_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_friend_requests')
    created_at = models.DateTimeField(auto_now_add=True)
    is_accepted = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)

    class Meta:
        unique_together = ('from_user', 'to_user')
        verbose_name = "Запрос в друзья"
        verbose_name_plural = "Запросы в друзья"

    def __str__(self):
        return f"{self.from_user.username} → {self.to_user.username}"