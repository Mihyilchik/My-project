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

    avatar = models.ImageField(
        upload_to='avatars/', 
        null=True, 
        blank=True, 
        verbose_name='Аватар'
    )
    
    # Настройки для личного профиля
    profile_products_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Товары в профиле')
    profile_posts_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Посты в профиле')
    
    # Настройки для избранного
    profile_fav_products_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Избранные товары')
    profile_fav_posts_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Избранные посты')
    
    # Настройки для страниц сайта
    site_comments_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Комментарии на сайте')
    site_products_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Товары на сайте')
    site_posts_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Посты на сайте')

    def __str__(self):
        return f"Профиль для {self.user.username}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()