from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm 
from .models import Profile

User = get_user_model()

# --- Форма авторизации ---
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

# --- Форма регистрации ---
class CustomUserCreationForm(UserCreationForm):
    # Меняем 22 на 20
    username = forms.CharField(
        max_length=20, 
        label='Имя пользователя',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Максимум 20 символов'})
    )
    
    email = forms.EmailField(
        required=True, 
        label='Email', 
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@mail.com'})
    )
    
    otp_code = forms.CharField(
        max_length=6,
        required=False,
        label='Код подтверждения',
        help_text='Введите 6-значный код из письма',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: 123456'})
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'otp_code')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'id': 'id_password1'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'id': 'id_password2'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Пользователь с такой почтой уже существует.")
        return email

# --- Форма настроек ---
class ProfileSettingsForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        label='Имя пользователя (Логин)',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    
    email = forms.EmailField(
        required=True, 
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    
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
            self.fields['email'].initial = user.email 

    def clean_username(self):
        username = self.cleaned_data.get('username')
        user = self.instance.user
        if User.objects.filter(username=username).exclude(pk=user.pk).exists():
            raise forms.ValidationError("Это имя пользователя уже занято.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        user = self.instance.user
        if email:
            if User.objects.filter(email=email).exclude(pk=user.pk).exists():
                raise forms.ValidationError("Эта почта уже используется другим пользователем.")
        return email

    def save(self, commit=True):
        profile = super().save(commit=False)
        username = self.cleaned_data.get('username')
        email = self.cleaned_data.get('email')
        
        profile.user.username = username
        profile.user.email = email
        
        if commit:
            profile.user.save()
            profile.save()
        return profile