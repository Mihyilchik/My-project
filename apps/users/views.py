from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView as BaseLoginView, LogoutView as BaseLogoutView
from django.core.paginator import Paginator
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView
from django.views.generic.list import MultipleObjectMixin
from apps.users.forms import CustomAuthenticationForm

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


class ProfileView(DetailView, MultipleObjectMixin):
    model = User
    slug_url_kwarg = 'username'
    slug_field = 'username'
    template_name = 'users/pages/profile.html'
    context_object_name = 'user'
    paginate_by = 3 

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.prefetch_related('posts', 'products')

    def get_context_data(self, **kwargs):
        user = self.object
        posts_list = user.posts.all()
        context = super().get_context_data(object_list=posts_list, **kwargs)
        
        context['posts'] = context['page_obj']
        context['posts_page_obj'] = context['page_obj']
        
        products_list = user.products.all()
        p_page = self.request.GET.get('products_page', 1)
        products_paginator = Paginator(products_list, 6)
        
        try:
            context['products'] = products_paginator.page(p_page)
        except Exception:
            context['products'] = products_paginator.page(1)
            
        context['products_page_obj'] = context['products']
        
        if 'object_list' in context:
            del context['object_list']
            
        return context
