import bleach
from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model
from unidecode import unidecode
from django.urls import reverse

User = get_user_model()

class Post(models.Model):
    STATUS_CHOICES = (
        ('published', 'Опубликован'),
        ('draft', 'Черновик'),
    )

    title = models.CharField(max_length=200, verbose_name="Заголовок")
    slug = models.SlugField(max_length=200, unique=True, editable=False)
    category = models.ForeignKey(
        'Category',
        related_name='posts',
        on_delete=models.CASCADE,
        verbose_name="Категория"
    )
    tags = models.ManyToManyField("Tag", related_name='posts', blank=True, verbose_name="Теги")
    image = models.ImageField(upload_to='post_images/', null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    text = models.TextField(verbose_name="Текст")
    created_at = models.DateTimeField(auto_now_add=True)

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts'
    )
    status = models.CharField(choices=STATUS_CHOICES, default='draft', verbose_name="Статус")
    views = models.PositiveIntegerField(default=0, verbose_name="Просмотры")
    viewed_by_users = models.ManyToManyField(
        User, related_name='viewed_posts',
        blank=True,
        verbose_name="Просмотрено пользователями"
    )
    liked_by_users = models.ManyToManyField(
        User,
        related_name='liked_posts',
        blank=True,
        verbose_name="Лайки"
    )
    likes_count = models.IntegerField(default=0, verbose_name="Количество лайков")

    disliked_by_users = models.ManyToManyField(
        User,
        related_name='disliked_posts',
        blank=True,
        verbose_name="Дизлайки"
    )
    dislikes_count = models.IntegerField(default=0, verbose_name="Количество дизлайков")
    favorited_by = models.ManyToManyField(
        User,
        related_name='favorite_posts',
        blank=True,
        verbose_name="В избранном у пользователей"
    )

    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'пост'
        verbose_name_plural = '1. Посты'

    def get_safe_text(self):
        allowed_tags = [
            'b', 'i', 'u', 'em', 'strong', 'a', 'p', 'br', 
            'ul', 'ol', 'li', 'blockquote', 'code', 'pre', 
            'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 
            'div', 'span'
        ]
        allowed_attrs = {
            'a': ['href', 'title', 'target', 'rel'],
            '*': ['class'] 
        }
        
        cleaned_text = bleach.clean(self.text, tags=allowed_tags, attributes=allowed_attrs, strip=True)
        return cleaned_text

    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={'post_slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(unidecode(self.title))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Tag(models.Model):
    name = models.CharField(max_length=50, verbose_name="Название")
    slug = models.SlugField(max_length=50, unique=True, editable=False)

    class Meta:
        verbose_name = "Тег для постов"
        verbose_name_plural = "5. Теги для постов"

    def get_absolute_url(self):
        return reverse('blog:tag_posts', kwargs={'tag_slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            import uuid
            from django.utils.text import slugify
            slug_candidate = slugify(unidecode(self.name))
            if not slug_candidate:
                slug_candidate = "tag"
            if Tag.objects.filter(slug=slug_candidate).exists():
                slug_candidate = f"{slug_candidate}-{uuid.uuid4().hex[:4]}"
            self.slug = slug_candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"#{self.name}"


class ProductTag(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название") # Увеличили до 100
    slug = models.SlugField(max_length=100, unique=True, editable=False)

    class Meta:
        verbose_name = "Тег для товара"
        verbose_name_plural = "6. Теги для товаров"

    def __str__(self):
        return f"#{self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            import uuid
            from django.utils.text import slugify
            slug_candidate = slugify(unidecode(self.name))
            if not slug_candidate:
                slug_candidate = "tag"
            
            slug_candidate = slug_candidate[:90]
            
            if ProductTag.objects.filter(slug=slug_candidate).exists():
                slug_candidate = f"{slug_candidate[:85]}-{uuid.uuid4().hex[:4]}"
            self.slug = slug_candidate
        super().save(*args, **kwargs)


class Category(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    slug = models.SlugField(max_length=50, unique=True, editable=False)

    class Meta:
        verbose_name = 'категория постов'
        verbose_name_plural = '3. Категории постов'

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(unidecode(self.name))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('blog:category_posts', kwargs={'category_slug': self.slug})


class Manufacturer(models.Model):
    name = models.CharField(max_length=150, verbose_name="Название")
    country = models.CharField(max_length=100, verbose_name="Страна")
    website = models.URLField(blank=True, null=True, verbose_name="Сайт")
    description = models.TextField(blank=True, verbose_name="Описание")

    class Meta:
        verbose_name = 'производитель'
        verbose_name_plural = '8. Производители'

    def __str__(self):
        return self.name


class ProductCategory(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    slug = models.SlugField(max_length=50, unique=True, editable=False)

    class Meta:
        verbose_name = 'категория товара'
        verbose_name_plural = '4. Категории товаров'

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(unidecode(self.name))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    PRODUCT_STATUS_CHOICES = (
        ('pending', 'На проверке'),
        ('published', 'Опубликовано'),
        ('rejected', 'Отклонено'),
    )

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products', verbose_name="Владелец")
    title = models.CharField(max_length=200, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    image = models.ImageField(upload_to='product_images/', null=True, blank=True, verbose_name="Картинка товара")
    status = models.CharField(max_length=20, choices=PRODUCT_STATUS_CHOICES, default='pending', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")
    likes_count = models.PositiveIntegerField(default=0, verbose_name="Количество лайков")
    dislikes_count = models.PositiveIntegerField(default=0, verbose_name="Количество дизлайков")
    category = models.ForeignKey(ProductCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.PROTECT, null=True, blank=True, related_name='products')
    tags = models.ManyToManyField(ProductTag, related_name='products', blank=True, verbose_name="Теги")

    def get_absolute_url(self):
        return reverse('blog:product_detail', kwargs={'product_id': self.id})

    favorited_by = models.ManyToManyField(
        User,
        related_name='favorite_products',
        blank=True,
        verbose_name="В избранном у пользователей"
    )

    views = models.PositiveIntegerField(default=0, verbose_name="Просмотры")
    viewed_by_users = models.ManyToManyField(
        User,
        related_name='viewed_products',
        blank=True,
        verbose_name="Просмотрено пользователями"
    )


    class Meta:
        ordering = ['-created_at']
        verbose_name = 'товар'
        verbose_name_plural = '2. Товары'

    def __str__(self):
        return self.title

    def clean(self):
        if self.title and len(self.title.strip()) < 6:
            raise ValidationError({'title': "Название товара должно содержать минимум 6 символов."})
        if self.price is not None and self.price <= 0:
            raise ValidationError({'price': "Цена должна быть строго больше 0."})

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name="Пост")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments', verbose_name="Автор")
    text = models.TextField(verbose_name="Текст комментария")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='replies', 
        verbose_name="Родительский комментарий"
    )

    def get_all_descendants(self):
        descendants = []
        for reply in self.replies.all().order_by('created_at'):
            descendants.append(reply)
            descendants.extend(reply.get_all_descendants())
        return descendants

    def get_root(self):
        if self.parent:
            return self.parent.get_root()
        return self
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'комментарий'
        verbose_name_plural = '7. Комментарии'

    def __str__(self):
        return f'Комментарий от {self.author} к {self.post}'

class PostImage(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='post_images/gallery/')

    class Meta:
        verbose_name = 'Фото поста'
        verbose_name_plural = 'Фотографии постов'

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='product_images/gallery/')

    class Meta:
        verbose_name = 'Фото товара'
        verbose_name_plural = 'Фотографии товаров'

class PostModeration(Post):
    class Meta:
        proxy = True
        verbose_name = 'Пост (Модерация)'
        verbose_name_plural = 'Посты на модерации'

class ProductModeration(Product):
    class Meta:
        proxy = True
        verbose_name = 'Товар (Модерация)'
        verbose_name_plural = 'Товары на модерации'

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает оплаты'),
        ('paid', 'Оплачен'),
        ('shipped', 'Отправлен'),
        ('delivered', 'Доставлен'),
        ('cancelled', 'Отменён'),
    ]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Пользователь")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Итого")
    payment_id = models.CharField(max_length=100, blank=True, verbose_name="ID платежа в ЮKassa")
    customer_name = models.CharField(max_length=255, blank=True, verbose_name="Имя покупателя")
    customer_phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    customer_email = models.EmailField(blank=True, verbose_name="Email")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Заказ"
        verbose_name_plural = "9. Заказы"

    def __str__(self):
        return f"Заказ №{self.id} от {self.created_at.strftime('%d.%m.%Y')}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name="Заказ")
    product = models.ForeignKey('Product', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Товар")
    title = models.CharField(max_length=255, verbose_name="Название")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")

    def total(self):
        return self.price * self.quantity

    class Meta:
        verbose_name = "Товар в заказе"
        verbose_name_plural = "Товары в заказе"


class ShippingAddress(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='shipping_address', verbose_name="Заказ")
    full_address = models.CharField(max_length=500, verbose_name="Полный адрес")
    postal_code = models.CharField(max_length=10, blank=True, verbose_name="Индекс")
    region = models.CharField(max_length=100, blank=True, verbose_name="Регион")
    city = models.CharField(max_length=100, blank=True, verbose_name="Город")
    street = models.CharField(max_length=200, blank=True, verbose_name="Улица")
    house = models.CharField(max_length=20, blank=True, verbose_name="Дом")
    block = models.CharField(max_length=20, blank=True, verbose_name="Корпус/Строение")
    flat = models.CharField(max_length=20, blank=True, verbose_name="Квартира")
    geo_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Широта")
    geo_lon = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Долгота")

    class Meta:
        verbose_name = "Адрес доставки"
        verbose_name_plural = "Адреса доставки"

    def __str__(self):
        return self.full_address