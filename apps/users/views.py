from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView as BaseLoginView, LogoutView as BaseLogoutView
from django.core.paginator import Paginator
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from django.template.loader import render_to_string
from django.http import JsonResponse
from apps.users.forms import CustomAuthenticationForm, ProfileSettingsForm, CustomUserCreationForm
from .models import Profile
from django.views import View
from django.contrib import messages
from django.core.mail import send_mail
from django.contrib import messages
import random
from django.core.mail import send_mail
import random
from django.views.decorators.http import require_POST
User = get_user_model()


class RegisterView(CreateView):
    template_name = 'users/pages/register.html'
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        otp_code = form.cleaned_data.get('otp_code')
        session_otp = self.request.session.get('registration_otp')

        # Если код не введен или не совпадает
        if not otp_code or str(otp_code) != str(session_otp):
            form.add_error('otp_code', 'Неверный код подтверждения или код не был запрошен.')
            return self.form_invalid(form)

        # Если код верный — создаем пользователя
        response = super().form_valid(form)
        del self.request.session['registration_otp'] # Очищаем сессию
        messages.success(self.request, "Почта подтверждена! Теперь вы можете войти.")
        return response


class LoginView(BaseLoginView):
    template_name = 'users/pages/login.html'
    authentication_form = CustomAuthenticationForm

    def form_invalid(self, form):
        messages.warning(self.request, "Ошибка входа! Проверьте логин и пароль.")
        return super().form_invalid(form)

    def get_success_url(self):
        next_url = self.request.GET.get('next')
        if next_url:
            return next_url
        return reverse_lazy('blog:home_page')


class LogoutView(BaseLogoutView):
    next_page = reverse_lazy('blog:home_page')


class ProfileView(DetailView):
    model = User
    slug_url_kwarg = 'username'
    slug_field = 'username'
    template_name = 'users/pages/profile.html'
    context_object_name = 'user'

    def get_queryset(self):
        return super().get_queryset().prefetch_related(
            'posts__tags', 'posts__category', 'products__tags', 'products__category'
        )

    def get_context_data(self, **kwargs):
        self.object_list = self.get_queryset() 
        user = self.object
        context = super().get_context_data(**kwargs)
        active_tab = self.request.GET.get('tab', 'favorite_products')
        
        # Мои посты
        posts_list = user.posts.all()
        posts_paginator = Paginator(posts_list, 3)
        context['posts_page_obj'] = posts_paginator.get_page(self.request.GET.get('page', 1))
        context['posts'] = context['posts_page_obj']
        
        # Мои товары
        products_list = user.products.all()
        products_paginator = Paginator(products_list, 6)
        context['products_page_obj'] = products_paginator.get_page(self.request.GET.get('products_page', 1))
        context['products'] = context['products_page_obj']
        context['has_products'] = user.products.exists()
        
        # Избранные товары
        favorite_products = user.favorite_products.all()
        fp_paginator = Paginator(favorite_products, 6)
        context['favorite_products_page_obj'] = fp_paginator.get_page(self.request.GET.get('favorite_products_page', 1))
        context['favorite_products'] = context['favorite_products_page_obj']
        
        # Избранные посты
        favorite_posts = user.favorite_posts.all()
        fpo_paginator = Paginator(favorite_posts, 3)
        context['favorite_posts_page_obj'] = fpo_paginator.get_page(self.request.GET.get('favorite_posts_page', 1))
        context['favorite_posts'] = context['favorite_posts_page_obj']

        # Настройки
        context['profile_products_nav'] = user.profile.profile_products_nav
        context['profile_posts_nav'] = user.profile.profile_posts_nav
        context['profile_fav_products_nav'] = user.profile.profile_fav_products_nav
        context['profile_fav_posts_nav'] = user.profile.profile_fav_posts_nav
        context['profile_products_nav'] = 'infinite'
        context['profile_posts_nav'] = 'infinite'
        context['profile_fav_products_nav'] = 'infinite'
        context['profile_fav_posts_nav'] = 'infinite'
            
        context['active_tab'] = active_tab
        return context

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        context = self.get_context_data()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            fetch_type = request.GET.get('fetch')
            html, next_url = '', ''

            # Мои товары
            if fetch_type == 'products' and context['profile_products_nav'] == 'infinite':
                html = render_to_string('users/includes/profile_product_cards.html', {'products': context['products']}, request=request)
                if context['products_page_obj'].has_next():
                    query = request.GET.copy()
                    query['products_page'] = context['products_page_obj'].next_page_number()
                    query['fetch'] = 'products'
                    query['tab'] = 'products'
                    next_url = '?' + query.urlencode()
                    
            # Мои посты
            elif fetch_type == 'posts' and context['profile_posts_nav'] == 'infinite':
                html = render_to_string('users/includes/profile_post_cards.html', {'posts': context['posts']}, request=request)
                if context['posts_page_obj'].has_next():
                    query = request.GET.copy()
                    query['page'] = context['posts_page_obj'].next_page_number()
                    query['fetch'] = 'posts'
                    query['tab'] = 'posts'
                    next_url = '?' + query.urlencode()

            # Избранные товары
            elif fetch_type == 'fav_products' and context['profile_fav_products_nav'] == 'infinite':
                html = render_to_string('users/includes/profile_product_cards.html', {'products': context['favorite_products']}, request=request)
                if context['favorite_products_page_obj'].has_next():
                    query = request.GET.copy()
                    query['favorite_products_page'] = context['favorite_products_page_obj'].next_page_number()
                    query['fetch'] = 'fav_products'
                    query['tab'] = 'favorite_products'
                    next_url = '?' + query.urlencode()

            # Избранные посты
            elif fetch_type == 'fav_posts' and context['profile_fav_posts_nav'] == 'infinite':
                html = render_to_string('users/includes/profile_post_cards.html', {'posts': context['favorite_posts']}, request=request)
                if context['favorite_posts_page_obj'].has_next():
                    query = request.GET.copy()
                    query['favorite_posts_page'] = context['favorite_posts_page_obj'].next_page_number()
                    query['fetch'] = 'fav_posts'
                    query['tab'] = 'favorite_posts'
                    next_url = '?' + query.urlencode()
                    
            return JsonResponse({'html': html, 'next_url': next_url})
            
        return self.render_to_response(context)


class SettingsView(LoginRequiredMixin, UpdateView):
    model = Profile
    template_name = 'users/pages/settings.html'
    form_class = ProfileSettingsForm
    success_url = reverse_lazy('users:settings')

    def get_object(self, queryset=None):
        profile, created = Profile.objects.get_or_create(user=self.request.user)
        
        if profile.site_products_nav == 'buttons':
            profile.site_products_nav = 'infinite'
            profile.site_posts_nav = 'infinite'
            profile.site_comments_nav = 'infinite'
            profile.save()
            
        return profile

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.method == 'POST' and 'change_password' in self.request.POST:
            context['password_form'] = PasswordChangeForm(user=self.request.user, data=self.request.POST)
        else:
            context['password_form'] = PasswordChangeForm(user=self.request.user)
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        if 'change_password' in request.POST:
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Пароль успешно изменен!')
                return redirect(self.success_url)
            else:
                form = self.get_form()
                return self.render_to_response(self.get_context_data(form=form, password_form=password_form))
        form = self.get_form()
        if form.is_valid():
            messages.success(request, 'Настройки успешно сохранены!')
            return self.form_valid(form)
        return self.form_invalid(form)

class AvatarUploadView(LoginRequiredMixin, View):
    """Отдельная вьюха только для аватарки."""

    def post(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)

        # Удаление
        if 'clear_avatar' in request.POST:
            profile.avatar = None
            profile.save()
            messages.success(request, 'Аватар удалён.')
            return redirect('users:settings')

        # Загрузка
        file = request.FILES.get('avatar')
        if not file:
            messages.warning(request, 'Файл не выбран.')
            return redirect('users:settings')

        if file.size > 5 * 1024 * 1024:
            messages.error(request, 'Файл больше 5 МБ.')
            return redirect('users:settings')

        if not file.name.lower().endswith(('.png', '.jpg', '.jpeg')):
            messages.error(request, 'Только JPG или PNG.')
            return redirect('users:settings')

        # Сжатие
        from PIL import Image
        from io import BytesIO
        from django.core.files.uploadedfile import InMemoryUploadedFile
        import sys

        img = Image.open(file)
        if img.height > 300 or img.width > 300:
            img.thumbnail((300, 300), Image.Resampling.LANCZOS)
            output = BytesIO()
            fmt = img.format if img.format else 'JPEG'
            img.save(output, format=fmt, quality=85)
            output.seek(0)
            file = InMemoryUploadedFile(
                output, 'ImageField',
                f"{file.name.split('.')[0]}.{fmt.lower()}",
                f'image/{fmt.lower()}', sys.getsizeof(output), None
            )

        profile.avatar = file
        profile.save()
        messages.success(request, 'Аватар обновлён.')
        return redirect('users:settings')

@require_POST
def send_otp_view(request):
    email = request.POST.get('email')
    if not email:
        return JsonResponse({'status': 'error', 'message': 'Введите email'})
    otp = str(random.randint(100000, 999999))
    request.session['registration_otp'] = otp
    
    try:
        send_mail(
            subject='Подтверждение регистрации',
            message=f'Ваш код подтверждения: {otp}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        return JsonResponse({'status': 'success', 'message': 'Код отправлен на почту!'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'Ошибка отправки: {e}'})