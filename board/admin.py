from django.contrib import admin
from .models import Category, Advertisement, Reply

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'created_at', 'status')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'content', 'author__username')
    date_hierarchy = 'created_at'
    raw_id_fields = ('author',)
    prepopulated_fields = {}

@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ('advertisement', 'author', 'created_at', 'status')
    list_filter = ('status', 'created_at')
    search_fields = ('content', 'author__username', 'advertisement__title')
    raw_id_fields = ('advertisement', 'author')
