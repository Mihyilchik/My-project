from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from apps.blog.models import Product 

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

    # Меняем количество постов на 3
    posts_paginator = Paginator(user_posts, 3)
    posts_page_number = request.GET.get('posts_page')
    posts_page_obj = posts_paginator.get_page(posts_page_number)

    # Меняем количество товаров на 6
    products_paginator = Paginator(user_products, 6)
    products_page_number = request.GET.get('products_page')
    products_page_obj = products_paginator.get_page(products_page_number)

    context = {
        'posts': posts_page_obj,
        'products': products_page_obj,
        'posts_page_obj': posts_page_obj,
        'products_page_obj': products_page_obj,
    }
    return render(request, 'users/pages/profile.html', context)



@require_POST
def logout_view(request):
    auth_logout(request)
    return redirect("blog:home_page")
