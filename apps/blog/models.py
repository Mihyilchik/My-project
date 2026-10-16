from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from unidecode import unidecode
from django.urls import reverse
User = get_user_model()


class Post(models.Model):
    STATUS_CHOICES = (
        ('published', 'Опубликован'),
        ('draft', 'Черновик')
    )

    title = models.CharField(max_length=200, verbose_name="Заголовок")
    slug = models.SlugField(max_length=200, unique=True,  editable=False)
    category = models.ForeignKey(
        'Category',
        related_name='posts',
        on_delete=models.CASCADE,
        verbose_name="Категория"
    )
    tags = models.ManyToManyField("Tag", related_name='posts', blank=True, verbose_name='Теги')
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



    class Meta:
        ordering = ['-created_at']
        verbose_name = 'пост'
        verbose_name_plural = 'посты'


    def get_absolute_url(self):
        # return f"/posts/{self.slug}/"
        # return reverse('blog:post_detail', args=[self.slug])
        return reverse('blog:post_detail', kwargs={'post_slug': self.slug})


    def get_absolute_url(self):
        return reverse('blog:category_posts', kwargs={'category_slug': self.slug})



    def get_absolute_url(self):
        # return f"/posts/{self.slug}/"
        # return reverse('blog:post_detail', args=[self.slug])
        return reverse('blog:post_detail', kwargs={'post_slug': self.slug})
    
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(unidecode(self.title))
        super().save(*args, **kwargs)


    def __str__(self):
        return self.title



class Tag(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    slug = models.SlugField(max_length=50, unique=True, editable=False)

    class Meta:
        verbose_name = "тег"
        verbose_name_plural = "теги"
        # db_table = "blog_tags"

    def get_absolute_url(self):
        return reverse('blog:tag_posts', kwargs={'tag_slug': self.slug})

    def save(self, *args, **kwargs):
            if not self.slug:
                import uuid
                slug_candidate = slugify(unidecode(self.name))
                
                if not slug_candidate:
                    slug_candidate = "tag"
                
                if Tag.objects.filter(slug=slug_candidate).exists():
                    slug_candidate = f"{slug_candidate}-{uuid.uuid4().hex[:4]}"
                    
                self.slug = slug_candidate
                
            super().save(*args, **kwargs)

    def __str__(self):
        return f'#{self.name}'


class Category(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    slug = models.SlugField(max_length=50, unique=True, editable=False)

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'категории'

    def save(self, *args, **kwargs):
        if not self.slug:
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
        verbose_name_plural = 'производители'

    def __str__(self):
        return self.name


class ProductCategory(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    slug = models.SlugField(max_length=50, unique=True, editable=False)

    class Meta:
        verbose_name = 'категория товара'
        verbose_name_plural = 'категории товаров'

    def save(self, *args, **kwargs):
        if not self.slug:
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

    category = models.ForeignKey(ProductCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='products', verbose_name="Категория")
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.PROTECT, null=True, blank=True, related_name='products', verbose_name="Производитель")

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'товар'
        verbose_name_plural = 'товары'

    def __str__(self):
        return self.title

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.title and len(self.title.strip()) < 6:
            raise ValidationError({'title': "Название товара должно содержать минимум 6 символов."})
        if self.price is None or self.price <= 0:
            raise ValidationError({'price': "Цена должна быть строго больше 0."})
