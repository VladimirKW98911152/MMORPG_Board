from django import forms
from django.core.exceptions import ValidationError
from .models import Advertisement, Reply, Category
from ckeditor.widgets import CKEditorWidget

class AdvertisementForm(forms.ModelForm):
    content = forms.CharField(widget=CKEditorWidget(), label='Содержание')
    
    def __init__(self, *args, **kwargs):
        categories = kwargs.pop('categories', None)
        super().__init__(*args, **kwargs)
        
        if categories is not None:
            self.fields['category'].queryset = categories
            self.fields['category'].empty_label = "-- Выберите категорию --"
    
    class Meta:
        model = Advertisement
        fields = ['category', 'title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите заголовок'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'category': 'Категория',
            'title': 'Заголовок',
            'content': 'Содержание',
        }
    
    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 5:
            raise ValidationError('Заголовок должен содержать минимум 5 символов')
        return title

class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Введите ваш отклик здесь...'
            }),
        }
        labels = {
            'content': 'Текст отклика',
        }
    
    def clean_content(self):
        content = self.cleaned_data['content']
        if len(content) < 10:
            raise ValidationError('Отклик должен содержать минимум 10 символов')
        return content

class ReplyFilterForm(forms.Form):
    advertisement = forms.ModelChoiceField(
        queryset=Advertisement.objects.none(),
        required=False,
        empty_label="Все объявления",
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Фильтр по объявлению"
    )
    status = forms.ChoiceField(
        choices=[('', 'Все статусы'), ('pending', 'Ожидает'), ('accepted', 'Принят'), ('rejected', 'Отклонен')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Статус"
    )
    
    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['advertisement'].queryset = Advertisement.objects.filter(author=user)
