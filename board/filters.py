import django_filters
from django import forms
from .models import Advertisement

class AdvertisementFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(
        lookup_expr='icontains',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по заголовку...'}),
        label='Заголовок'
    )
    
    category = django_filters.ModelChoiceFilter(
        queryset=Advertisement.objects.values_list('category', flat=True).distinct(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Категория'
    )
    
    created_after = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='gte',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label='Дата от'
    )
    
    created_before = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='lte',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label='Дата до'
    )
    
    class Meta:
        model = Advertisement
        fields = ['title', 'category', 'created_after', 'created_before']
