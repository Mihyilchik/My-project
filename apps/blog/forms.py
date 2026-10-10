from django import forms
from .models import Post, Product 

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        # 1. Добавляем 'image' в список полей
        fields = ['title', 'image', 'text']
        
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Максимальная длина 200 символов',
                'class': 'form-control'  # Добавит красивый стиль от Bootstrap
            }),
            # 2. Добавляем виджет для картинки с нужным классом Bootstrap
            'image': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'text': forms.Textarea(attrs={
                'rows': 3,
                'cols': 20,
                'class': 'form-control'  # Добавит красивый стиль от Bootstrap
            })
        }
        
        # 3. Добавляем человеческое название поля
        labels = {
            'title': 'Заголовок поста:',
            'image': 'Картинка поста:',
            'text': 'Текст поста:'
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if len(title) < 10:
            raise forms.ValidationError("Заголовок не должен быть короче 10 символов.")
        return title


# НОВАЯ ФОРМА ДЛЯ ТОВАРОВ (которую мы добавили)
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['title', 'description', 'price']
        
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': "Введите название товара"
            }),
            'description': forms.Textarea(attrs={
                'rows': 4,
                'cols': 20,
                'placeholder': "Введите описание товара"
            }),
            'price': forms.NumberInput(attrs={
                'placeholder': "0.00"
            })
        }
        
        labels = {
            'title': 'Название товара:',
            'description': 'Описание товара:',
            'price': 'Цена (руб.):'
        }