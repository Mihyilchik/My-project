from django.shortcuts import get_object_or_404, redirect, render
from .models import Product
from .models import Post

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
        title = request.POST.get('title', '').strip()
        text = request.POST.get('text', '').strip()
        price_raw = request.POST.get('price', '').strip()
        errors = {}
        if errors:
            context = {
                'errors': errors,
                'title': title,
                'text': text,
                'price': price_raw,
            }
            return render(request, 'blog/pages/post_add.html', context)
        Post.objects.create(title=title, text=text)
        return redirect('post_list_view')
    return render(request, 'blog/pages/post_add.html')