from django import forms
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from unidecode import unidecode
from .models import Post, Product
from .models import Post, Product, Comment



class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault(
            "widget",
            MultipleFileInput(attrs={'multiple': True, 'class': 'form-control', 'id': 'multiple-files-input'}) 
        )
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_clean(d, initial) for d in data]
        return [single_clean(data, initial)]

class PostForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'ⓘ Введите теги через запятую (с пробелом)'
        }),
        label="Теги",
        help_text="- можно указать несколько тегов",
    )
    images = MultipleFileField(
        required=False,
        label="Добавьте фотографии (до 5 шт.)"
    )
    def clean_images(self):
        images = self.cleaned_data.get('images', [])
        images = [img for img in images if img is not None]
        if len(images) > 5:
            raise ValidationError("Можно загрузить не более 5 фотографий")
        return images

    class Meta:
        model = Post
        fields = ['title', 'category', 'tags_input', 'text', 'images']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'ⓘ Максимальная длина 200 символов',
                'class': 'form-control',
            }),
            'category': forms.Select(attrs={
                'class': 'form-control',
            }),
            'text': forms.Textarea(attrs={
                'rows': 3,
                'cols': 20,
                'class': 'form-control',
            }),
        }
        labels = {
            'title': 'Заголовок поста:',
            'text': 'Текст поста:',
            'category': 'Категория поста:',
        }
        help_texts = {
            'category': '* - можно выбрать только одну категорию',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].empty_label = "ⓘ Выберите тему"

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 8:
            raise ValidationError("Заголовок не должен быть короче 8 символов.")
        generated_slug = slugify(unidecode(title))
        queryset = Post.objects.filter(slug=generated_slug)
        if self.instance and self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise ValidationError("Пост с таким заголовком уже существует")
        return title

    def clean_tags_input(self):
        tags_string = self.cleaned_data.get('tags_input', '') or ''
        tag_names = [
            tag_name.strip().lower()
            for tag_name in tags_string.split(',')
            if tag_name.strip()
        ]
        return tag_names


class ProductForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите теги через запятую (с пробелом)'
        }),
        label="Теги",
        help_text="можно указать несколько тегов"
    )
    images = MultipleFileField(
        required=False,
        label="Дополнительные фото (до 5 шт.)"
    )
    def clean_tags_input(self):
        tags_string = self.cleaned_data.get('tags_input', '') or ''
        tag_names = [
            tag_name.strip().lower()
            for tag_name in tags_string.split(',')
            if tag_name.strip()
        ]
        return tag_names


    class Meta:
        model = Product
        fields = ['title', 'category', 'manufacturer', 'tags_input',
                    'description', 'price', 'image', 'images']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Введите название товара',
                'class': 'form-control',
            }),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'manufacturer': forms.Select(attrs={'class': 'form-control'}),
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
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'title': 'Название товара:',
            'category': 'Категория товара:',
            'manufacturer': 'Производитель:',
            'description': 'Описание товара:',
            'price': 'Цена (руб.):',
            'image': 'Картинка товара:',
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text', 'parent']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Напишите ваш комментарий...',
            }),
            'parent': forms.HiddenInput(),
        }
        labels = {
            'text': '', 
        }