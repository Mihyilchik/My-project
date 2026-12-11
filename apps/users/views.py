import time
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash, logout
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView as BaseLoginView, LogoutView as BaseLogoutView
from django.core.paginator import Paginator
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from django.template.loader import render_to_string
from django.http import JsonResponse, HttpResponseForbidden
from django.views import View
from django.core.mail import send_mail
from django.views.decorators.http import require_POST
import random
from django_ratelimit.decorators import ratelimit
from apps.users.forms import (
    CustomAuthenticationForm,
    ProfileSettingsForm,
    CustomUserCreationForm,
    UserAddressForm,
)
from .models import Profile, BlockedIP, UserAddress
from altcha import verify_solution
from .telegram_utils import send_telegram_message
from django.core.cache import cache

User = get_user_model()


class RegisterView(CreateView):
    template_name = 'users/pages/register.html'
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('users:login')

    def get(self, request, *args, **kwargs):
        request.session['registration_form_loaded_at'] = time.time()
        return super().get(request, *args, **kwargs)

    def form_valid(self, form):
        otp_code = form.cleaned_data.get('otp_code')
        session_otp = self.request.session.get('registration_otp')
        if not otp_code or str(otp_code) != str(session_otp):
            form.add_error('otp_code', 'Неверный код подтверждения.')
            return self.form_invalid(form)

        response = super().form_valid(form)
        del self.request.session['registration_otp']
        if 'registration_form_loaded_at' in self.request.session:
            del self.request.session['registration_form_loaded_at']
        messages.success(self.request, "Почта подтверждена! Теперь вы можете войти.")
        return response

    def form_invalid(self, form):
        website_url = self.request.POST.get('website_url')

        if website_url:
            ip = self.request.META.get('REMOTE_ADDR')
            BlockedIP.objects.get_or_create(
                ip_address=ip,
                defaults={'reason': 'Honeypot triggered (website_url filled)'}
            )
            return HttpResponseForbidden("Доступ запрещен. Вы забанены.")

        return super().form_invalid(form)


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
            'posts__tags', 'posts__category',
            'products__tags', 'products__category'
        )

    def get_context_data(self, **kwargs):
        self.object_list = self.get_queryset()
        user = self.object
        context = super().get_context_data(**kwargs)
        active_tab = self.request.GET.get('tab', 'favorite_products')

        context['posts_page_obj'] = Paginator(user.posts.all(), 3).get_page(
            self.request.GET.get('page', 1)
        )
        context['posts'] = context['posts_page_obj']

        context['products_page_obj'] = Paginator(user.products.all(), 6).get_page(
            self.request.GET.get('products_page', 1)
        )
        context['products'] = context['products_page_obj']
        context['has_products'] = user.products.exists()

        context['favorite_products_page_obj'] = Paginator(
            user.favorite_products.all(), 6
        ).get_page(self.request.GET.get('favorite_products_page', 1))
        context['favorite_products'] = context['favorite_products_page_obj']

        context['favorite_posts_page_obj'] = Paginator(
            user.favorite_posts.all(), 3
        ).get_page(self.request.GET.get('favorite_posts_page', 1))
        context['favorite_posts'] = context['favorite_posts_page_obj']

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
            if fetch_type == 'products':
                html = render_to_string(
                    'users/includes/profile_product_cards.html',
                    {'products': context['products']}, request=request
                )
                if context['products_page_obj'].has_next():
                    query = request.GET.copy()
                    query['products_page'] = context['products_page_obj'].next_page_number()
                    query['fetch'] = 'products'
                    query['tab'] = 'products'
                    next_url = '?' + query.urlencode()
            elif fetch_type == 'posts':
                html = render_to_string(
                    'users/includes/profile_post_cards.html',
                    {'posts': context['posts']}, request=request
                )
                if context['posts_page_obj'].has_next():
                    query = request.GET.copy()
                    query['page'] = context['posts_page_obj'].next_page_number()
                    query['fetch'] = 'posts'
                    query['tab'] = 'posts'
                    next_url = '?' + query.urlencode()
            elif fetch_type == 'fav_products':
                html = render_to_string(
                    'users/includes/profile_product_cards.html',
                    {'products': context['favorite_products']}, request=request
                )
                if context['favorite_products_page_obj'].has_next():
                    query = request.GET.copy()
                    query['favorite_products_page'] = context['favorite_products_page_obj'].next_page_number()
                    query['fetch'] = 'fav_products'
                    query['tab'] = 'favorite_products'
                    next_url = '?' + query.urlencode()
            elif fetch_type == 'fav_posts':
                html = render_to_string(
                    'users/includes/profile_post_cards.html',
                    {'posts': context['favorite_posts']}, request=request
                )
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
        return profile

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = self.object
        bot_username = "Rumo_site_bot"
        context['telegram_link'] = f"https://t.me/{bot_username}?start={profile.telegram_link_token}"

        if self.request.method == 'POST' and 'change_password' in self.request.POST:
            context['password_form'] = PasswordChangeForm(
                user=self.request.user, data=self.request.POST
            )
        else:
            context['password_form'] = PasswordChangeForm(user=self.request.user)

        if 'address_form' in kwargs:
            context['address_form'] = kwargs['address_form']
        else:
            address = UserAddress.objects.filter(profile=profile).first()
            context['address_form'] = UserAddressForm(instance=address)

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        if 'save_address' in request.POST:
            address = UserAddress.objects.filter(profile=request.user.profile).first()
            address_form = UserAddressForm(request.POST, instance=address)
            if address_form.is_valid():
                addr = address_form.save(commit=False)
                addr.profile = request.user.profile
                addr.save()
                messages.success(request, 'Адрес доставки сохранён!')
                return redirect(self.success_url)

            form = self.get_form()
            return self.render_to_response(
                self.get_context_data(form=form, address_form=address_form)
            )

        if 'change_password' in request.POST:
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Пароль успешно изменен!')
                return redirect(self.success_url)
            form = self.get_form()
            return self.render_to_response(
                self.get_context_data(form=form, password_form=password_form)
            )

        if 'change_password_otp' in request.POST:
            new_pass = request.POST.get('new_password_otp')
            otp = request.POST.get('otp_code_password')
            session_otp = request.session.get('password_reset_otp')

            if not session_otp or otp != session_otp:
                messages.error(request, "Неверный или просроченный код подтверждения.")
            elif not new_pass or len(new_pass) < 8:
                messages.error(request, "Пароль должен быть не менее 8 символов.")
            else:
                request.user.set_password(new_pass)
                request.user.save()
                update_session_auth_hash(request, request.user)
                del request.session['password_reset_otp']
                messages.success(request, 'Пароль успешно изменен через код!')
                return redirect(self.success_url)

            form = self.get_form()
            return self.render_to_response(self.get_context_data(form=form))

        form = self.get_form()
        if form.is_valid():
            email = form.cleaned_data.get('email')

            if email != request.user.email:
                otp = form.cleaned_data.get('email_otp')
                session_otp = request.session.get('email_change_otp')
                pending_email = request.session.get('pending_new_email')

                if email != pending_email or otp != session_otp:
                    form.add_error(
                        'email_otp',
                        "Неверный код или почта была изменена после запроса кода."
                    )
                    return self.form_invalid(form)

                del request.session['email_change_otp']
                del request.session['pending_new_email']

            messages.success(request, 'Настройки успешно сохранены!')
            return self.form_valid(form)

        return self.form_invalid(form)


class AvatarUploadView(LoginRequiredMixin, View):
    def post(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)

        if 'clear_avatar' in request.POST:
            profile.avatar = None
            profile.save()
            messages.success(request, 'Аватар удалён.')
            return redirect('users:settings')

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
                f'image/{fmt.lower()}',
                sys.getsizeof(output), None
            )

        profile.avatar = file
        profile.save()
        messages.success(request, 'Аватар обновлён.')
        return redirect('users:settings')


class DeleteAccountView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        password = request.POST.get('password_confirm')

        if not password:
            messages.error(request, "Введите пароль для удаления аккаунта.")
            return redirect('users:settings')

        if not request.user.check_password(password):
            messages.error(request, "Неверный пароль. Аккаунт не был удален.")
            return redirect('users:settings')

        user = request.user
        logout(request)
        user.delete()

        messages.success(request, "Ваш аккаунт был успешно удален. Вы всегда можете зарегистрироваться снова.")
        return redirect('blog:home_page')


@require_POST
@ratelimit(key='ip', rate='3/d', method='POST', block=True)
@ratelimit(key='post:email', rate='1/2m', method='POST', block=True)
def send_otp_view(request):
    loaded_at = request.session.get('registration_form_loaded_at')
    if not loaded_at or (time.time() - loaded_at) < 3.0:
        return JsonResponse({
            'status': 'error',
            'message': 'Пожалуйста, не так быстро. Подождите пару секунд.'
        })

    email = request.POST.get('email')
    altcha_token = request.POST.get('altcha')

    if not email:
        return JsonResponse({'status': 'error', 'message': 'Введите email'})
    if not altcha_token:
        return JsonResponse({'status': 'error', 'message': 'Подтвердите, что вы не робот.'})

    try:
        result = verify_solution(altcha_token, hmac_secret=settings.ALTCHA_HMAC_KEY)
        if not result.verified:
            return JsonResponse({'status': 'error', 'message': 'Неверный токен капчи.'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'Ошибка капчи: {e}'})

    otp = str(random.randint(100000, 999999))
    request.session['registration_otp'] = otp
    try:
        send_mail(
            'Подтверждение регистрации',
            f'Ваш код: {otp}',
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False
        )
        return JsonResponse({'status': 'success', 'message': 'Код отправлен на почту!'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'Ошибка отправки: {e}'})


@require_POST
def send_email_change_otp(request):
    new_email = request.POST.get('new_email')
    selected_method = request.POST.get('notification_method')

    if selected_method in ['email', 'telegram']:
        request.user.profile.notification_method = selected_method
        request.user.profile.save()

    if not new_email:
        return JsonResponse({'status': 'error', 'message': 'Введите новый email'})
    if User.objects.filter(email=new_email).exists():
        return JsonResponse({'status': 'error', 'message': 'Этот email уже занят'})

    profile = request.user.profile
    otp = str(random.randint(100000, 999999))

    if profile.notification_method == 'telegram' and profile.telegram_chat_id:
        request.session['email_change_otp'] = otp
        request.session['pending_new_email'] = new_email

        success = send_telegram_message(
            profile.telegram_chat_id,
            f" <b>Смена почты</b>\n\nВаш код для привязки новой почты <b>{new_email}</b>: <code>{otp}</code>"
        )
        if success:
            return JsonResponse({'status': 'success', 'message': 'Код отправлен в Telegram!'})
        return JsonResponse({'status': 'error', 'message': 'Ошибка отправки в Telegram. Проверьте Chat ID.'})

    cache_key = f'email_change_otp_limit_{request.user.id}'
    if cache.get(cache_key):
        return JsonResponse({
            'status': 'error',
            'message': 'Код на почту можно запрашивать не чаще 1 раза в день. Используйте Telegram.'
        })

    request.session['email_change_otp'] = otp
    request.session['pending_new_email'] = new_email

    try:
        send_mail(
            'Смена почты',
            f'Код для привязки этой почты: {otp}',
            settings.DEFAULT_FROM_EMAIL,
            [new_email],
            fail_silently=False
        )
        cache.set(cache_key, True, timeout=86400)
        return JsonResponse({'status': 'success', 'message': 'Код отправлен на новую почту!'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'Ошибка: {e}'})


@require_POST
def send_password_reset_otp(request):
    selected_method = request.POST.get('notification_method')

    if selected_method in ['email', 'telegram']:
        request.user.profile.notification_method = selected_method
        request.user.profile.save()

    user = request.user
    profile = user.profile
    otp = str(random.randint(100000, 999999))

    if profile.notification_method == 'telegram' and profile.telegram_chat_id:
        request.session['password_reset_otp'] = otp
        success = send_telegram_message(
            profile.telegram_chat_id,
            f"🔐 <b>Сброс пароля</b>\n\nВаш код для смены пароля на сайте: <code>{otp}</code>"
        )
        if success:
            return JsonResponse({'status': 'success', 'message': 'Код отправлен в Telegram!'})
        return JsonResponse({'status': 'error', 'message': 'Ошибка отправки в Telegram. Проверьте Chat ID.'})

    if not user.email:
        return JsonResponse({'status': 'error', 'message': 'Нет привязанной почты'})

    cache_key = f'password_reset_otp_limit_{request.user.id}'
    if cache.get(cache_key):
        return JsonResponse({
            'status': 'error',
            'message': 'Код на почту можно запрашивать не чаще 1 раза в день. Используйте Telegram.'
        })

    request.session['password_reset_otp'] = otp

    try:
        send_mail(
            'Сброс пароля',
            f'Код для смены пароля: {otp}',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False
        )
        cache.set(cache_key, True, timeout=86400)
        return JsonResponse({'status': 'success', 'message': 'Код отправлен на вашу почту!'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'Ошибка: {e}'})