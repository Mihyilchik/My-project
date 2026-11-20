from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from .models import Profile

User = get_user_model()

class CustomAuthenticationForm(AuthenticationForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields['username'].label = 'Email или имя пользователя'
        self.fields['username'].widget.attrs.update({
            'placeholder': 'Введите email или имя пользователя'
        })
        self.error_messages.update({
            'invalid_login': (
                "Пожалуйста, введите корректные email/имя пользователя и пароль. "
                "Обратите внимание, что оба поля могут быть чувствительными к регистру."
            )
        })


class ProfileSettingsForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        label='Имя пользователя (Логин)',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    
    # --- Мои материалы ---
    profile_products_nav = forms.ChoiceField(
        choices=Profile.PAGINATION_CHOICES,
        label='Товары в моём профиле:',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    profile_posts_nav = forms.ChoiceField(
        choices=Profile.PAGINATION_CHOICES,
        label='Посты в моём профиле:',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    # --- Избранные материалы ---
    profile_fav_products_nav = forms.ChoiceField(
        choices=Profile.PAGINATION_CHOICES,
        label='Избранные товары в профиле:',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    profile_fav_posts_nav = forms.ChoiceField(
        choices=Profile.PAGINATION_CHOICES,
        label='Избранные посты в профиле:',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    # --- На страницах сайта ---
    site_products_nav = forms.ChoiceField(
        choices=Profile.PAGINATION_CHOICES,
        label='Товары на главной странице:',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    site_posts_nav = forms.ChoiceField(
        choices=Profile.PAGINATION_CHOICES,
        label='Посты на странице постов:',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    site_comments_nav = forms.ChoiceField(
        choices=Profile.PAGINATION_CHOICES,
        label='Комментарии к постам:', 
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Profile
        fields = [
            'profile_products_nav', 
            'profile_posts_nav', 
            'profile_fav_products_nav',
            'profile_fav_posts_nav', 
            'site_products_nav', 
            'site_posts_nav', 
            'site_comments_nav'
        ] 

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['username'].initial = user.username

    def clean_username(self):
        username = self.cleaned_data.get('username')
        user = self.instance.user
        if User.objects.filter(username=username).exclude(pk=user.pk).exists():
            raise forms.ValidationError("Это имя пользователя уже занято.")
        return username

    def save(self, commit=True):
        profile = super().save(commit=False)
        username = self.cleaned_data.get('username')
        profile.user.username = username
        if commit:
            profile.user.save()
            profile.save()
        return profile