from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string

class Command(BaseCommand):
    help = 'Отправляет тестовые email для проверки работы'

    def handle(self, *args, **options):
        subject = 'Тестовое письмо от MMORPG Board'
        
        html_message = """
        <h2>Тестовое письмо</h2>
        <p>Если вы видите это письмо, значит email отправка работает корректно!</p>
        <p>Это письмо отправлено автоматически для тестирования.</p>
        """
        
        plain_message = "Тестовое письмо от MMORPG Board"
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
                html_message=html_message,
                fail_silently=False,
            )
            self.stdout.write(
                self.style.SUCCESS('Тестовое письмо успешно отправлено!')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Ошибка при отправке письма: {str(e)}')
            )
