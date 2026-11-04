from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView as BaseLoginView, LogoutView as BaseLogoutView
from django.core.paginator import Paginator
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from django.views.generic.list import MultipleObjectMixin
from django.template.loader import render_to_string # ВАЖНО
from django.http import JsonResponse # ВАЖНО

from apps.users.forms import CustomAuthenticationForm, ProfileSettingsForm
from .models import Profile

User = get_user_model()


class RegisterView(CreateView):
    template_name = 'users/pages/register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        messages.success(self.request, "Вы успешно зарегистрировались! Теперь вы можете войти.")
        return super().form_valid(form)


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


class ProfileView(DetailView): # Убрали MultipleObjectMixin
    model = User
    slug_url_kwarg = 'username'
    slug_field = 'username'
    template_name = 'users/pages/profile.html'
    context_object_name = 'user'

    def get_queryset(self):
        # Оптимизация: подтягиваем связанные данные одним запросом
        return super().get_queryset().prefetch_related(
            'posts__tags', 
            'posts__category', 
            'products__tags', 
            'products__category'
        )

    def get_context_data(self, **kwargs):
        # Устанавливаем object_list, чтобы избежать ошибки
        self.object_list = self.get_queryset() 
        
        user = self.object
        context = super().get_context_data(**kwargs)
        
        # Определяем активную вкладку из URL (по умолчанию - товары)
        active_tab = self.request.GET.get('tab', 'products')
        
        # Пагинация для постов
        posts_list = user.posts.all()
        page_number = self.request.GET.get('page', 1)
        posts_paginator = Paginator(posts_list, 3) # 3 поста на страницу
        context['posts_page_obj'] = posts_paginator.get_page(page_number)
        context['posts'] = context['posts_page_obj']
        
        # Пагинация для товаров
        products_list = user.products.all()
        p_page = self.request.GET.get('products_page', 1)
        products_paginator = Paginator(products_list, 6) # 6 товаров на страницу
        context['products_page_obj'] = products_paginator.get_page(p_page)
        context['products'] = context['products_page_obj']
        
        # Настройки отображения
        if hasattr(user, 'profile'):
            context['profile_products_nav'] = user.profile.profile_products_nav
            context['profile_posts_nav'] = user.profile.profile_posts_nav
        else:
            context['profile_products_nav'] = 'buttons'
            context['profile_posts_nav'] = 'buttons'
            
        context['active_tab'] = active_tab
        return context

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        context = self.get_context_data()
        
        # Обработка AJAX для бесконечного скролла
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            if request.GET.get('fetch') == 'products':
                html = render_to_string('users/includes/profile_product_cards.html', context, request=request)
                next_url = ''
                if context['products_page_obj'].has_next():
                    query = request.GET.copy()
                    query['products_page'] = context['products_page_obj'].next_page_number()
                    query['fetch'] = 'products'
                    next_url = '?' + query.urlencode()
            else:
                html = render_to_string('users/includes/profile_post_cards.html', context, request=request)
                next_url = ''
                if context['posts_page_obj'].has_next():
                    query = request.GET.copy()
                    query['page'] = context['posts_page_obj'].next_page_number()
                    query['fetch'] = 'posts'
                    next_url = '?' + query.urlencode()
                    
            return JsonResponse({'html': html, 'next_url': next_url})
            
        return self.render_to_response(context)

class SettingsView(LoginRequiredMixin, UpdateView):
    model = Profile
    template_name = 'users/pages/settings.html'
    form_class = ProfileSettingsForm
    success_url = reverse_lazy('users:settings')

    def get_object(self, queryset=None):
        # Автоматически находим профиль вошедшего пользователя, либо создаем, если его нет
        profile, created = Profile.objects.get_or_create(user=self.request.user)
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
        
        # Обработка формы смены пароля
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
        
        # Обработка стандартной формы изменения профиля и скролла
        form = self.get_form()
        if form.is_valid():
            messages.success(request, 'Настройки успешно сохранены!')
            return self.form_valid(form)
        return self.form_invalid(form)
