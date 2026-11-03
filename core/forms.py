from django import forms
from .models import Observation

class ObservationForm(forms.ModelForm):
    class Meta:
        model = Observation
        fields = ['species', 'photo', 'location', 'notes']
        widgets = {
            'species': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: Парк Горького'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ваши заметки о встрече'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'species': 'Какой вид вы встретили?',
            'photo': 'Фотография',
            'location': 'Место встречи',
            'notes': 'Заметки',
        }