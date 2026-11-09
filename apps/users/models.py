from django.db import models
from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

User = get_user_model()

class Profile(models.Model):
    PAGINATION_CHOICES = [
        ('buttons', 'Кнопки переключения'),
        ('infinite', 'Бесконечный скролл'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Настройки для личного профиля
    profile_products_nav = models.CharField(
        max_length=10,
        choices=PAGINATION_CHOICES,
        default='buttons',
        verbose_name='Товары в профиле'
    )
    profile_posts_nav = models.CharField(
        max_length=10,
        choices=PAGINATION_CHOICES,
        default='buttons',
        verbose_name='Посты в профиле'
    )
    # Выбор коментариев
    site_comments_nav = models.CharField(
        max_length=10,
        choices=PAGINATION_CHOICES,
        default='buttons',
        verbose_name='Комментарии на сайте'
    )
    # Настройки для общих страниц сайта (ленты)
    site_products_nav = models.CharField(
        max_length=10,
        choices=PAGINATION_CHOICES,
        default='buttons',
        verbose_name='Товары на сайте'
    )
    site_posts_nav = models.CharField(
        max_length=10,
        choices=PAGINATION_CHOICES,
        default='buttons',
        verbose_name='Посты на сайте'
    )

    def __str__(self):
        return f"Профиль для {self.user.username}"


# Сигналы для автоматического создания профиля при регистрации пользователя
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
