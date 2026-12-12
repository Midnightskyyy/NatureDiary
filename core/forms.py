from .uploads import DiaryImageField
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import (
    Observation, Species, Classification, Continent, Habitat, Country,
    DiscussionPost, Collection, Profile
)


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Логин'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Пароль'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Повтор пароля'})


class ObservationForm(forms.ModelForm):
    class Meta:
        model = Observation
        field_classes = {'photo': DiaryImageField}
        fields = ['species', 'photo', 'location', 'notes', 'publish_to_discussion', 'include_notes_in_discussion']
        widgets = {
            'species': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: Парк Горького'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ваши заметки о встрече'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
            'publish_to_discussion': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'include_notes_in_discussion': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'species': 'Какой вид вы встретили?',
            'photo': 'Фотография',
            'location': 'Место встречи',
            'notes': 'Заметки',
            'publish_to_discussion': 'Опубликовать в обсуждении вида?',
            'include_notes_in_discussion': 'Добавить в обсуждение заметку?',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['species'].queryset = Species.objects.all().order_by('name')


class AreaForm(forms.Form):
    continents = forms.ModelMultipleChoiceField(
        queryset=Continent.objects.order_by('name'), required=False, label="Континенты",
        widget=forms.CheckboxSelectMultiple
    )
    habitats = forms.ModelMultipleChoiceField(
        queryset=Habitat.objects.order_by('name'), required=False, label="Среды обитания",
        widget=forms.CheckboxSelectMultiple
    )
    countries = forms.ModelMultipleChoiceField(
        queryset=Country.objects.order_by('name'), required=False, label="Страны",
        widget=forms.CheckboxSelectMultiple
    )


class SpeciesCreateForm(AreaForm, forms.ModelForm):
    kingdom = forms.CharField(max_length=100, required=False, label="Царство", widget=forms.TextInput(attrs={'class': 'form-control'}))
    phylum = forms.CharField(max_length=100, required=False, label="Тип/Отдел", widget=forms.TextInput(attrs={'class': 'form-control'}))
    class_name = forms.CharField(max_length=100, required=False, label="Класс", widget=forms.TextInput(attrs={'class': 'form-control'}))
    order = forms.CharField(max_length=100, required=False, label="Отряд/Порядок", widget=forms.TextInput(attrs={'class': 'form-control'}))
    family = forms.CharField(max_length=100, required=False, label="Семейство", widget=forms.TextInput(attrs={'class': 'form-control'}))
    genus = forms.CharField(max_length=100, required=False, label="Род", widget=forms.TextInput(attrs={'class': 'form-control'}))
    species_name = forms.CharField(max_length=100, required=False, label="Вид (латинское название)", widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Species
        field_classes = {'image': DiaryImageField}
        fields = ['name', 'category', 'short_description', 'full_description', 'image', 'rarity']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'short_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'full_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'rarity': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 10}),
        }

    def save(self, commit=True):
        species = super().save(commit=False)
        if commit:
            species.save()
            Classification.objects.update_or_create(
                species=species,
                defaults={
                    'kingdom': self.cleaned_data.get('kingdom', ''),
                    'phylum': self.cleaned_data.get('phylum', ''),
                    'class_name': self.cleaned_data.get('class_name', ''),
                    'order': self.cleaned_data.get('order', ''),
                    'family': self.cleaned_data.get('family', ''),
                    'genus': self.cleaned_data.get('genus', ''),
                    'species_name': self.cleaned_data.get('species_name', ''),
                }
            )
            self._save_m2m()
            species.continents.set(self.cleaned_data.get('continents', []))
            species.habitats.set(self.cleaned_data.get('habitats', []))
            species.countries.set(self.cleaned_data.get('countries', []))
        return species
    
class DiscussionPostForm(forms.ModelForm):
    class Meta:
        model = DiscussionPost
        field_classes = {'photo': DiaryImageField}
        fields = ['text', 'photo']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ваше сообщение...'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {'text': 'Сообщение', 'photo': 'Прикрепить фото'}


    def clean(self):
        data = super().clean()
        if 'photo' not in self.errors and not (data.get('text') or data.get('photo')):
            raise forms.ValidationError('Напишите сообщение или прикрепите фотографию.')
        return data


class ProfileEditForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True, label="Имя пользователя", widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Profile
        field_classes = {'avatar': DiaryImageField}
        fields = ['avatar']
        widgets = {'avatar': forms.FileInput(attrs={'class': 'form-control'})}
        labels = {'avatar': 'Аватар'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['username'].initial = self.instance.user.username

    def clean_username(self):
        name = self.cleaned_data['username']
        if User.objects.exclude(pk=self.instance.user_id).filter(username=name).exists():
            raise forms.ValidationError('Это имя уже занято.')
        return name

    def save(self, commit=True):
        profile = super().save(commit=False)
        profile.user.username = self.cleaned_data['username']
        profile.user.save()
        if commit:
            profile.save()
        return profile


class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        field_classes = {'image': DiaryImageField}
        fields = ['name', 'description', 'image', 'criterion_type', 'criterion_value']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'criterion_type': forms.Select(attrs={'class': 'form-select'}),
            'criterion_value': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: Животные'}),
        }