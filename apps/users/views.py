from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model

# Правильный импорт через папку apps
from apps.blog.models import Product 
from apps.blog.models import Post
user = get_user_model()

def register_view(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect('users:login')
    return render(request, 'users/pages/register.html', {'form': form})


def login_view(request):
    form = AuthenticationForm(data=request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            auth_login(request, form.get_user())
            next_url = request.GET.get('next', 'users:profile')
            return redirect(next_url)
    return render(request, 'users/pages/login.html', {'form': form})


@login_required
def profile_view(request):
    user_posts = request.user.posts.all()
    user_products = Product.objects.filter(owner=request.user)
    
    context = {
        'posts': user_posts,
        'products': user_products,
    }
    return render(request, 'users/pages/profile.html', context)


@require_POST
def logout_view(request):
    auth_logout(request)
    return redirect("blog:home_page")