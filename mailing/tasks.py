from celery import shared_task
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from board.models import Advertisement, Category
from django.db.models import Count

@shared_task
def send_weekly_newsletter():
    week_ago = timezone.now() - timedelta(days=7)
    new_advertisements = Advertisement.objects.filter(
        created_at__gte=week_ago,
        status='published'
    ).select_related('category', 'author')
    
    if not new_advertisements.exists():
        return
    
    users = User.objects.filter(is_active=True)
    
    for user in users:
        user_ads = new_advertisements
        
        if user_ads.exists():
            subject = 'Еженедельная рассылка новых объявлений на MMORPG Board'
            
            context = {
                'user': user,
                'advertisements': user_ads[:10],
                'total_count': user_ads.count(),
                'week_start': week_ago.date(),
                'week_end': timezone.now().date(),
                'site_url': settings.SITE_URL,
            }
            
            html_message = render_to_string('mailing/weekly_newsletter.html', context)
            plain_message = render_to_string('mailing/weekly_newsletter.txt', context)
            
            email = EmailMultiAlternatives(
                subject=subject,
                body=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email],
            )
            email.attach_alternative(html_message, "text/html")
            email.send()

@shared_task
def send_new_advertisement_notification(advertisement_id):
    advertisement = Advertisement.objects.get(id=advertisement_id)
    
    users = User.objects.filter(is_active=True)
    
    for user in users:
        subject = f'Новое объявление в категории {advertisement.category.name}'
        
        context = {
            'user': user,
            'advertisement': advertisement,
            'site_url': settings.SITE_URL,
        }
        
        html_message = render_to_string('mailing/new_advertisement_email.html', context)
        plain_message = render_to_string('mailing/new_advertisement_email.txt', context)
        
        email = EmailMultiAlternatives(
            subject=subject,
            body=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email],
        )
        email.attach_alternative(html_message, "text/html")
        email.send()

@shared_task
def send_statistics_email():
    """Ежемесячная статистика"""
    month_ago = timezone.now() - timedelta(days=30)
    
    stats = {
        'total_ads': Advertisement.objects.filter(created_at__gte=month_ago).count(),
        'total_replies': Advertisement.objects.filter(replies__created_at__gte=month_ago)
                         .annotate(reply_count=Count('replies'))
                         .aggregate(total=Count('replies'))['total'],
        'top_categories': Category.objects.annotate(
            ad_count=Count('advertisement', filter=models.Q(advertisement__created_at__gte=month_ago))
        ).order_by('-ad_count')[:5],
    }
    
    admin_users = User.objects.filter(is_staff=True)
    
    for admin in admin_users:
        subject = 'Ежемесячная статистика MMORPG Board'
        
        context = {
            'admin': admin,
            'stats': stats,
            'month': month_ago.strftime('%B %Y'),
            'site_url': settings.SITE_URL,
        }
        
        html_message = render_to_string('mailing/admin_statistics_email.html', context)
        plain_message = render_to_string('mailing/admin_statistics_email.txt', context)
        
        email = EmailMultiAlternatives(
            subject=subject,
            body=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[admin.email],
        )
        email.attach_alternative(html_message, "text/html")
        email.send()
