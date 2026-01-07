from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.html import strip_tags

from .models import Reply

@receiver(post_save, sender=Reply)
def reply_created_email(sender, instance, created, **kwargs):
    if created:
        try:
            subject = f'Новый отклик на ваше объявление "{instance.advertisement.title}"'
            
            html_message = render_to_string('mailing/reply_created_email.html', {
                'reply': instance,
                'site_url': settings.SITE_URL,
            })
            
            plain_message = render_to_string('mailing/reply_created_email.txt', {
                'reply': instance,
                'site_url': settings.SITE_URL,
            })
            
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.advertisement.author.email],
                html_message=html_message,
                fail_silently=False,
            )
            
        except Exception as e:
            print(f"Ошибка при отправке email о новом отклике: {e}")

@receiver(post_save, sender=Reply)
def reply_accepted_email(sender, instance, created, **kwargs):
    if not created and instance.status == 'accepted':
        try:
            if Reply.objects.filter(pk=instance.pk, status='accepted').exists():
                subject = f'Ваш отклик на объявление "{instance.advertisement.title}" был принят!'
                
                html_message = render_to_string('mailing/reply_accepted_email.html', {
                    'reply': instance,
                    'site_url': settings.SITE_URL,
                })
                
                plain_message = render_to_string('mailing/reply_accepted_email.txt', {
                    'reply': instance,
                    'site_url': settings.SITE_URL,
                })
                
                send_mail(
                    subject=subject,
                    message=plain_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[instance.author.email],
                    html_message=html_message,
                    fail_silently=False,
                )
                
        except Exception as e:
            print(f"Ошибка при отправке email о принятии отклика: {e}")
