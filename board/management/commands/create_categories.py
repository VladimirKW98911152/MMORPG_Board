from django.core.management.base import BaseCommand
from board.models import Category

class Command(BaseCommand):
    help = 'Создает стандартные категории для MMORG'

    def handle(self, *args, **options):
        categories = [
            ('Танки', 'Защитники и танки для рейдов'),
            ('Хилы', 'Лекари и целители'),
            ('ДД', 'Уроноделы всех специализаций'),
            ('Торговцы', 'Продажа предметов и ресурсов'),
            ('Гилдмастеры', 'Набор в гильдии и статики'),
            ('Квестгиверы', 'Помощь с квестами'),
            ('Кузнецы', 'Кузнечное дело, оружие и броня'),
            ('Кожевники', 'Кожевенное дело, сумки и доспехи'),
            ('Зельевары', 'Алхимия, зелья и эликсиры'),
            ('Мастера заклинаний', 'Накладывание чар и магия'),
        ]
        
        created_count = 0
        for name, description in categories:
            # Создаем slug из названия
            slug = name.lower().replace(' ', '-').replace(',', '')
            
            category, created = Category.objects.get_or_create(
                name=name,
                defaults={'slug': slug}
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Создана категория: {name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'→ Категория уже существует: {name}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'\n Всего создано {created_count} новых категорий')
        )
