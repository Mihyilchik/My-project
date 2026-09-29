from django.shortcuts import render
from blog.models import Post
from .models import Product


def home_page_view(request):
    return render(request, template_name='blog/index.html')


def post_list_view(request):
    posts = Post.objects.all()
    return render(request, template_name='blog/post_list.html', context={'posts': posts})


def index(request):
    products = Product.objects.all()
    return render(request, 'blog/index.html', {'products': products})