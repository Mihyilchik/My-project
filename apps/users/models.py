from django.db import models
from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid
User = get_user_model()

class Profile(models.Model):
    PAGINATION_CHOICES = [
        ('buttons', 'Кнопки переключения'),
        ('infinite', 'Бесконечный скролл'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    telegram_link_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    avatar = models.ImageField(
        upload_to='avatars/', 
        null=True, 
        blank=True, 
        verbose_name='Аватар'
    )

    NOTIFICATION_CHOICES = [
        ('email', 'Email'),
        ('telegram', 'Telegram'),
    ]
    notification_method = models.CharField(
        max_length=10, 
        choices=NOTIFICATION_CHOICES, 
        default='email', 
        verbose_name='Способ получения кодов'
    )
    telegram_chat_id = models.CharField(
        max_length=50, 
        blank=True, 
        null=True, 
        verbose_name='Telegram Chat ID'
    )

    # Настройки для личного профиля
    profile_products_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Товары в профиле')
    profile_posts_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Посты в профиле')
    last_email_otp_sent = models.DateTimeField(null=True, blank=True, verbose_name="Последняя отправка кода на почту")
    
    # Настройки для избранного
    profile_fav_products_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Избранные товары')
    profile_fav_posts_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Избранные посты')
    
    # Настройки для страниц сайта
    site_comments_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Комментарии на сайте')
    site_products_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Товары на сайте')
    site_posts_nav = models.CharField(max_length=10, choices=PAGINATION_CHOICES, default='infinite', verbose_name='Посты на сайте')

    def __str__(self):
        return f"Профиль для {self.user.username}"

class BlockedIP(models.Model):
    ip_address = models.GenericIPAddressField(unique=True, verbose_name="IP-адрес")
    reason = models.CharField(max_length=255, blank=True, verbose_name="Причина блокировки")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата блокировки")

    def __str__(self):
        return f"{self.ip_address} ({self.reason})"

class UserAddress(models.Model):
    profile = models.OneToOneField(
        Profile, on_delete=models.CASCADE,
        related_name='default_address', verbose_name="Профиль"
    )
    full_address = models.CharField(max_length=500, blank=True, verbose_name="Полный адрес")
    postal_code = models.CharField(max_length=10, blank=True, verbose_name="Индекс")
    region = models.CharField(max_length=100, blank=True, verbose_name="Регион")
    city = models.CharField(max_length=100, blank=True, verbose_name="Город")
    street = models.CharField(max_length=200, blank=True, verbose_name="Улица")
    house = models.CharField(max_length=20, blank=True, verbose_name="Дом")
    block = models.CharField(max_length=20, blank=True, verbose_name="Корпус")
    flat = models.CharField(max_length=20, blank=True, verbose_name="Квартира")
    geo_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Широта")
    geo_lon = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Долгота")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлён")

    class Meta:
        verbose_name = "Адрес доставки по умолчанию"
        verbose_name_plural = "Адреса доставки по умолчанию"

    def __str__(self):
        return f"{self.profile.user.username}: {self.full_address or '—'}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()