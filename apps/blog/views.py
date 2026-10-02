from django.shortcuts import get_object_or_404, redirect, render
from blog.models import Post
from .models import Product


def home_page_view(request):
    return render(request, template_name='blog/pages/index.html')


def post_list_view(request):
    posts = Post.objects.all()
    return render(request, template_name='blog/pages/post_list.html', context={'posts': posts})


def index(request):
    products = Product.objects.all()
    return render(request, 'blog/pages/index.html', {'products': products})

def post_detail_view(request, post_id):
    # post = Post.objects.get(id=post_id)
    post = get_object_or_404(Post, id=post_id)
    return render(request, 'blog/pages/post_detail.html', {'post': post})

def post_add_view(request):
    if request.method == "POST":
        title = request.POST['title'].strip()
        text = request.POST['text'].strip()
        
        errors = {}
        if not title:
            errors['title'] = 'Заголовок поста обязателен к заполнению.'
            
        if not text:
            errors['text'] = 'Текст поста обязателен к заполнению.'
            
        if errors:
            context = {
                'errors': errors,
                'title': title,
                'text': text
            }
            return render(request, 'blog/pages/post_add.html', context)

            
        post = Post.objects.create(title=title, text=text)
        return render(request, 'blog/pages/post_add.html')
    return render(request, 'blog/post_add.html')