from django import forms
from blog.models import Post, Product 

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'text']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': "Максимальная длина 200 символов"
            }),
            'text': forms.Textarea(attrs={
                'rows': 3,
                'cols': 20
            })
        }
        labels = {
            'title': 'Заголовок поста:',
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