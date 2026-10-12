from django import forms
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from unidecode import unidecode
from .models import Post, Product



class PostForm(forms.ModelForm):
    class Meta:
        model = Post

        fields = ['title', 'category','tags', 'text','image']
        widgets = {
        'title': forms.TextInput(attrs={
            'placeholder': 'Максимальная длина 200 символов',
            'class': 'form-control',
        }),
        'category': forms.Select(attrs={
            'class': 'form-control',
        }),
        'tags': forms.SelectMultiple(attrs={
            'class': 'form-control',
        }),
        'text': forms.Textarea(attrs={
                    'rows': 3,
                    'cols': 20,
                    'class': 'form-control',
                }),
        'image': forms.FileInput(attrs={
            'class': 'form-control',
        }),
    }

    labels = {
        'tags': 'Теги:',
        'title': 'Заголовок поста:',
        'text': 'Текст поста:',
        'category': 'Категория поста:',
        'image': 'Картинка поста:',
        
    }

    help_texts = {
    'category': '* - можно выбрать только одну категорию',
    'tags': '* - можно выбрать несколько тегов',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].empty_label = "ⓘ Выберите тему"

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        
        if len(title) < 8:
            raise ValidationError("Заголовок не должен быть короче 8 символов.")
            
        generated_slug = slugify(unidecode(title))
        
        if Post.objects.filter(slug=generated_slug).exists():
            raise ValidationError("Пост с таким заголовком уже существует")
            
        return title


# НОВАЯ ФОРМА ДЛЯ ТОВАРОВ
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['title', 'description', 'price', 'image']
        
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Введите название товара',
                'class': 'form-control',
            }),
            'description': forms.Textarea(attrs={
                'rows': 4,
                'cols': 20,
                'placeholder': 'Введите описание товара',
                'class': 'form-control',
            }),
            'price': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'class': 'form-control',
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
            }),
        }

        labels = {
            'title': 'Название товара:',
            'description': 'Описание товара:',
            'price': 'Цена (руб.):',
            'image': 'Картинка товара:',
        }