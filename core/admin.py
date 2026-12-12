from django.contrib import admin
from django.db import models
from .uploads import DiaryImageField
from .models import (
    Profile, Category, Species, Observation,
    Quiz, Question, Answer, Chat, Message
)


class ImageAdminMixin:
    formfield_overrides = {models.ImageField: {"form_class": DiaryImageField}}


@admin.register(Profile)
class ProfileAdmin(ImageAdminMixin, admin.ModelAdmin):
    list_display = ('user', 'points')
    search_fields = ('user__username',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Species)
class SpeciesAdmin(ImageAdminMixin, admin.ModelAdmin):
    list_display = ('name', 'category', 'created_at')
    list_filter = ('category',)
    search_fields = ('name',)

@admin.register(Observation)
class ObservationAdmin(ImageAdminMixin, admin.ModelAdmin):
    list_display = ('user', 'species', 'location', 'observed_at')
    list_filter = ('species__category',)

# --- Настройка тестов ---
class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4

class QuestionInline(ImageAdminMixin, admin.StackedInline):
    model = Question
    extra = 1

@admin.register(Quiz)
class QuizAdmin(ImageAdminMixin, admin.ModelAdmin):
    list_display = ('title',)
    inlines = [QuestionInline]

@admin.register(Question)
class QuestionAdmin(ImageAdminMixin, admin.ModelAdmin):
    list_display = ('text', 'quiz')
    list_filter = ('quiz',)
    inlines = [AnswerInline]

# --- Модели мессенджера ---
@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at')
    filter_horizontal = ('participants',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'chat', 'sent_at', 'is_read')
    list_filter = ('is_read', 'chat')