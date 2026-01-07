from django.urls import path
from . import views

urlpatterns = [
    path('', views.AdvertisementListView.as_view(), name='home'),
    
    path('board/', views.AdvertisementListView.as_view(), name='advertisement_list'),
    
    path('advertisement/<int:pk>/', views.AdvertisementDetailView.as_view(), name='advertisement_detail'),
    path('advertisement/create/', views.AdvertisementCreateView.as_view(), name='advertisement_create'),
    path('advertisement/<int:pk>/edit/', views.AdvertisementUpdateView.as_view(), name='advertisement_edit'),
    path('advertisement/<int:pk>/delete/', views.AdvertisementDeleteView.as_view(), name='advertisement_delete'),
    path('advertisement/<int:pk>/reply/', views.create_reply, name='create_reply'),
    path('my-replies/', views.my_replies, name='my_replies'),
    path('reply/<int:pk>/accept/', views.accept_reply, name='accept_reply'),
    path('reply/<int:pk>/reject/', views.reject_reply, name='reject_reply'),
    path('reply/<int:pk>/delete/', views.delete_reply, name='delete_reply'),
    path('category/<slug:slug>/', views.category_posts, name='category_posts'),
    path('categories/', views.category_list, name='category_list'),
    path('advertisement/<int:pk>/like/', views.toggle_like, name='toggle_like'),
    path('advertisement/<int:pk>/likes-count/', views.advertisement_likes_count, name='advertisement_likes_count'),
]
