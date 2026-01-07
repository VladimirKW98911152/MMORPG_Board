from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST

from .models import Advertisement, Reply, Category, Like
from .forms import AdvertisementForm, ReplyForm, ReplyFilterForm
from .filters import AdvertisementFilter

class AdvertisementListView(ListView):
    model = Advertisement
    template_name = 'board/advertisement_list.html'
    context_object_name = 'advertisements'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = Advertisement.objects.all().order_by('-created_at')
        
        category_id = self.request.GET.get('category')
        search_query = self.request.GET.get('search', '')
        
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) | 
                Q(content__icontains=search_query)
            )
        
        return queryset.select_related('author', 'category')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        categories = Category.objects.all().annotate(
            ad_count=Count('advertisement')
        ).order_by('name')
        
        category_id = self.request.GET.get('category')
        category_name = None
        if category_id:
            try:
                category_name = Category.objects.get(id=category_id).name
            except Category.DoesNotExist:
                pass
        
        all_count = Advertisement.objects.count()
        reply_count = Reply.objects.count()
        
        if self.request.user.is_authenticated:
            user_ad_count = Advertisement.objects.filter(author=self.request.user).count()
        else:
            user_ad_count = 0
        
        context.update({
            'categories': categories,
            'category_name': category_name,
            'all_count': all_count,
            'reply_count': reply_count,
            'user_ad_count': user_ad_count,
        })
        
        return context

class AdvertisementDetailView(DetailView):
    model = Advertisement
    template_name = 'board/advertisement_detail.html'
    context_object_name = 'advertisement'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        context['reply_form'] = ReplyForm()
        
        if self.request.user.is_authenticated:
            context['user_replied'] = Reply.objects.filter(
                advertisement=self.object,
                author=self.request.user
            ).exists()
        else:
            context['user_replied'] = False
        
        similar_ads = self.object.category.advertisement_set.exclude(
            pk=self.object.pk
        ).order_by('-created_at')[:3]
        context['similar_ads'] = similar_ads
        
        context['categories'] = Category.objects.all()
        
        
        if self.request.user.is_authenticated:
            context['user_has_liked'] = self.object.is_liked_by_user(self.request.user)
        else:
            context['user_has_liked'] = False
        
        return context

class AdvertisementCreateView(LoginRequiredMixin, CreateView):
    model = Advertisement
    form_class = AdvertisementForm
    template_name = 'board/advertisement_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['categories'] = Category.objects.all()
        return kwargs
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, 'Объявление успешно создано!')
        return response
    
    def get_success_url(self):
        return reverse_lazy('advertisement_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

class AdvertisementUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Advertisement
    form_class = AdvertisementForm
    template_name = 'board/advertisement_form.html'
    
    def test_func(self):
        advertisement = self.get_object()
        return advertisement.author == self.request.user
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['categories'] = Category.objects.all()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Объявление успешно обновлено!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('advertisement_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

class AdvertisementDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Advertisement
    template_name = 'board/advertisement_confirm_delete.html'
    success_url = reverse_lazy('home')
    
    def test_func(self):
        advertisement = self.get_object()
        return advertisement.author == self.request.user
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Объявление успешно удалено!')
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

@login_required
def create_reply(request, pk):
    advertisement = get_object_or_404(Advertisement, pk=pk)
    
    if request.method == 'POST':
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.advertisement = advertisement
            reply.author = request.user
            
            existing_reply = Reply.objects.filter(
                advertisement=advertisement,
                author=request.user
            ).first()
            
            if existing_reply:
                messages.warning(request, 'Вы уже оставляли отклик на это объявление.')
            else:
                reply.save()
                messages.success(request, 'Ваш отклик успешно отправлен! Автор получит уведомление.')
            
            return redirect('advertisement_detail', pk=pk)
    else:
        form = ReplyForm()
    
    return render(request, 'board/advertisement_detail.html', {
        'advertisement': advertisement,
        'reply_form': form,
        'categories': Category.objects.all()
    })

@login_required
def my_replies(request):
    advertisements = Advertisement.objects.filter(author=request.user)
    replies = Reply.objects.filter(advertisement__author=request.user).select_related('advertisement', 'author')
    
    filter_form = ReplyFilterForm(request.user, request.GET or None)
    if filter_form.is_valid():
        advertisement_filter = filter_form.cleaned_data.get('advertisement')
        status_filter = filter_form.cleaned_data.get('status')
        
        if advertisement_filter:
            replies = replies.filter(advertisement=advertisement_filter)
        if status_filter:
            replies = replies.filter(status=status_filter)
    
    total_replies = replies.count()
    pending_replies = replies.filter(status='pending').count()
    accepted_replies = replies.filter(status='accepted').count()
    rejected_replies = replies.filter(status='rejected').count()
    
    paginator = Paginator(replies, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'board/my_replies.html', {
        'page_obj': page_obj,
        'filter_form': filter_form,
        'advertisements': advertisements,
        'total_replies': total_replies,
        'pending_replies': pending_replies,
        'accepted_replies': accepted_replies,
        'rejected_replies': rejected_replies,
        'categories': Category.objects.all(),
    })

@login_required
@require_POST
def accept_reply(request, pk):
    reply = get_object_or_404(Reply, pk=pk)
    
    if reply.advertisement.author != request.user:
        return HttpResponseForbidden()
    
    reply.status = 'accepted'
    reply.save()
    
    messages.success(request, 'Отклик принят! Пользователь получил уведомление.')
    return redirect('my_replies')

@login_required
@require_POST
def reject_reply(request, pk):
    reply = get_object_or_404(Reply, pk=pk)
    
    if reply.advertisement.author != request.user:
        return HttpResponseForbidden()
    
    reply.status = 'rejected'
    reply.save()
    
    messages.success(request, 'Отклик отклонен!')
    return redirect('my_replies')

@login_required
@require_POST
def delete_reply(request, pk):
    reply = get_object_or_404(Reply, pk=pk)
    
    if reply.advertisement.author != request.user:
        return HttpResponseForbidden()
    
    reply.delete()
    messages.success(request, 'Отклик удален!')
    return redirect('my_replies')

def category_posts(request, slug):
    category = get_object_or_404(Category, slug=slug)
    advertisements = Advertisement.objects.filter(
        category=category
    ).select_related('author').order_by('-created_at')
    
    paginator = Paginator(advertisements, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    all_count = Advertisement.objects.count()
    reply_count = Reply.objects.count()
    
    if request.user.is_authenticated:
        user_ad_count = Advertisement.objects.filter(author=request.user).count()
    else:
        user_ad_count = 0
    
    categories = Category.objects.all().annotate(
        ad_count=Count('advertisement')
    ).order_by('name')
    
    return render(request, 'board/advertisement_list.html', {
        'category': category,
        'category_name': category.name,
        'advertisements': page_obj,
        'page_obj': page_obj,
        'categories': categories,
        'all_count': all_count,
        'reply_count': reply_count,
        'user_ad_count': user_ad_count,
    })

def category_list(request):
    categories = Category.objects.all().annotate(
        ad_count=Count('advertisement')
    ).order_by('name')
    
    return render(request, 'board/category_list.html', {
        'categories': categories,
    })
    
@login_required
@require_POST
def toggle_like(request, pk):
    advertisement = get_object_or_404(Advertisement, pk=pk)
    
    like_exists = Like.objects.filter(
        advertisement=advertisement,
        user=request.user
    ).exists()
    
    if like_exists:
        Like.objects.filter(
            advertisement=advertisement,
            user=request.user
        ).delete()
        liked = False
        messages.success(request, 'Лайк удален')
    else:
        Like.objects.create(
            advertisement=advertisement,
            user=request.user
        )
        liked = True
        messages.success(request, 'Лайк добавлен')
    
    advertisement.update_likes_count()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'likes_count': advertisement.likes_count,
            'advertisement_id': advertisement.id
        })
    
    return redirect('advertisement_detail', pk=advertisement.pk)

def advertisement_likes_count(request, pk):
    advertisement = get_object_or_404(Advertisement, pk=pk)
    return JsonResponse({
        'likes_count': advertisement.likes_count,
        'is_liked': advertisement.is_liked_by_user(request.user) if request.user.is_authenticated else False
    })
