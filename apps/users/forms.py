from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm 
from django_altcha_widget import AltchaField 
from disposable_email_domains import blocklist as disposable_blocklist
from django.urls import reverse_lazy
from .models import Profile, UserAddress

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

class CustomUserCreationForm(UserCreationForm):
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

    captcha = AltchaField(
    display="overlay",
    auto="off", 
    challenge=reverse_lazy("users:altcha_challenge"),
    debug=True,
    
    hideLogo=True,   
    hideFooter=True,  
)

    website_url = forms.CharField(
        required=False,
        widget=forms.HiddenInput(attrs={'style': 'display:none;', 'autocomplete': 'off'}),
        label=''
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'otp_code', 'captcha')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'id': 'id_password1'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'id': 'id_password2'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Пользователь с такой почтой уже существует.")
        
        domain = email.split('@')[-1].lower()
        if domain in disposable_blocklist:
            raise forms.ValidationError("Регистрация с одноразовых почтовых ящиков запрещена.")
        
        return email

    def clean_website_url(self):
        website_url = self.cleaned_data.get('website_url')
        if website_url:
            raise forms.ValidationError("Обнаружена автоматическая активность.")
        return website_url

class ProfileSettingsForm(forms.ModelForm):
    username = forms.CharField(max_length=20, label='Имя пользователя (Логин)', widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True, label='Email', widget=forms.EmailInput(attrs={'class': 'form-control'}))
    current_password = forms.CharField(required=False, label='Текущий пароль', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    email_otp = forms.CharField(required=False, label='Код подтверждения', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '6-значный код'}))
    profile_products_nav = forms.ChoiceField(choices=Profile.PAGINATION_CHOICES, label='Товары в профиле', widget=forms.Select(attrs={'class': 'form-select'}))
    profile_posts_nav = forms.ChoiceField(choices=Profile.PAGINATION_CHOICES, label='Посты в профиле', widget=forms.Select(attrs={'class': 'form-select'}))
    profile_fav_products_nav = forms.ChoiceField(choices=Profile.PAGINATION_CHOICES, label='Избранные товары', widget=forms.Select(attrs={'class': 'form-select'}))
    profile_fav_posts_nav = forms.ChoiceField(choices=Profile.PAGINATION_CHOICES, label='Избранные посты', widget=forms.Select(attrs={'class': 'form-select'}))
    site_products_nav = forms.ChoiceField(choices=Profile.PAGINATION_CHOICES, label='Товары на главной', widget=forms.Select(attrs={'class': 'form-select'}))
    site_posts_nav = forms.ChoiceField(choices=Profile.PAGINATION_CHOICES, label='Посты на странице', widget=forms.Select(attrs={'class': 'form-select'}))
    site_comments_nav = forms.ChoiceField(choices=Profile.PAGINATION_CHOICES, label='Комментарии', widget=forms.Select(attrs={'class': 'form-select'}))

    notification_method = forms.ChoiceField(
        choices=Profile.NOTIFICATION_CHOICES, 
        label='Куда присылать коды?', 
        widget=forms.RadioSelect(attrs={'class': 'notification-toggle'})
    )
    telegram_chat_id = forms.CharField(
        required=False, 
        label='Ваш Telegram Chat ID', 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: 123456789'}),
        help_text='Узнать ID можно у бота @userinfobot'
    )

    class Meta:
        model = Profile
        fields = [
            'profile_products_nav', 'profile_posts_nav', 
            'profile_fav_products_nav', 'profile_fav_posts_nav', 
            'site_products_nav', 'site_posts_nav', 'site_comments_nav',
            'notification_method',
        ] 

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['username'].initial = self.user.username
            self.fields['email'].initial = self.user.email 
        if self.user and hasattr(self.user, 'profile'):
            self.fields['notification_method'].initial = self.user.profile.notification_method
            self.fields['telegram_chat_id'].initial = self.user.profile.telegram_chat_id

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        email = cleaned_data.get('email')
        current_password = cleaned_data.get('current_password')

        if self.user:
            if username != self.user.username:
                if not current_password: self.add_error('current_password', "Введите пароль, чтобы изменить логин.")
                elif not self.user.check_password(current_password): self.add_error('current_password', "Неверный текущий пароль.")
                if User.objects.filter(username=username).exclude(pk=self.user.pk).exists(): self.add_error('username', "Это имя пользователя уже занято.")
            if email != self.user.email:
                if not current_password: self.add_error('current_password', "Введите пароль, чтобы изменить почту.")
                elif not self.user.check_password(current_password): self.add_error('current_password', "Неверный текущий пароль.")
                if User.objects.filter(email=email).exclude(pk=self.user.pk).exists(): self.add_error('email', "Эта почта уже используется.")
        return cleaned_data

    def save(self, commit=True):
        profile = super().save(commit=False)
        profile.user.username = self.cleaned_data.get('username')
        profile.user.email = self.cleaned_data.get('email')
        if commit:
            profile.user.save()
            profile.save()
        return profile

class UserAddressForm(forms.ModelForm):
    flat = forms.CharField(
        required=True, 
        label="Квартира / Офис",
        error_messages={'required': 'Пожалуйста, укажите номер квартиры или офиса.'},
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'id': 'settings-addr-flat', 
            'placeholder': 'Квартира / Офис (обязательно)'
        })
    )

    class Meta:
        model = UserAddress
        fields = ['full_address', 'postal_code', 'region', 'city',
                    'street', 'house', 'block', 'flat', 'geo_lat', 'geo_lon']
        widgets = {
            'full_address': forms.TextInput(attrs={
                'class': 'form-control', 'id': 'settings-address-input',
                'autocomplete': 'off', 'placeholder': 'Начните вводить город и улицу...'
            }),
            'postal_code': forms.HiddenInput(attrs={'id': 'settings-addr-postal'}),
            'region':      forms.HiddenInput(attrs={'id': 'settings-addr-region'}),
            'city':        forms.HiddenInput(attrs={'id': 'settings-addr-city'}),
            'street':      forms.TextInput(attrs={'class': 'form-control', 'id': 'settings-addr-street', 'placeholder': 'Улица'}),
            'house':       forms.TextInput(attrs={'class': 'form-control', 'id': 'settings-addr-house', 'placeholder': 'Дом'}),
            'block':       forms.TextInput(attrs={'class': 'form-control', 'id': 'settings-addr-block', 'placeholder': 'Корпус (необязательно)'}),
            # flat мы уже переопределили выше
            'geo_lat':     forms.HiddenInput(attrs={'id': 'settings-addr-lat'}),
            'geo_lon':     forms.HiddenInput(attrs={'id': 'settings-addr-lon'}),
        }
        labels = {
            'full_address': 'Адрес (город, улица, дом)',
            'street': 'Улица', 'house': 'Дом',
            'block': 'Корпус', 'flat': 'Квартира',
        }