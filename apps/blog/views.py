from django.shortcuts import get_object_or_404, redirect, render
from .models import Post, Product
from .forms import PostForm, ProductForm
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.db.models import Q



def home_page_view(request):
    return render(request, template_name='blog/pages/index.html')


def post_list_view(request):
    posts = Post.objects.filter(status='published')
    return render(request, template_name='blog/pages/post_list.html', context={'posts': posts})


def index(request):
    products = Product.objects.all()
    return render(request, 'blog/pages/index.html', {'products': products})


def post_detail_view(request, post_id):
    if request.user.is_authenticated:
        condition = Q(id=post_id) & (Q(status="published") | Q(author=request.user))
    else:
        condition = Q(id=post_id) & Q(status="published")
        
    post = get_object_or_404(Post, condition)
    return render(request, 'blog/pages/post_detail.html', {'post': post})


@login_required
def post_add_view(request):
    form = PostForm(request.POST or None, request.FILES or None)

    if request.method == "POST":
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            
            return redirect('blog:post_detail', post_id=post.id)

    return render(
        request,
        'blog/pages/post_form.html',
        {
            "form": form,
            "title": "Добавить пост",
            "h1": "Новый пост",
            "submit_button_text": "Добавить",
        }
    )


def post_edit_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.user != post.author:
        return render(request, 'blog/pages/not_allowed.html')
    
    extra_context = {
        "title": "Редактировать пост",
        "h1": "Редактирование поста",
        "submit_button_text": "Сохранить",
    }
    
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES or None, instance=post) # Использует PostForm
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', post_id=post.id)
    else:
        form = PostForm(instance=post)
        
    context = {
        "form": form,
        **extra_context,
    }
    return render(request, 'blog/pages/post_form.html', context)


def product_edit_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.owner != request.user:
        from django.http import Http404
        raise Http404("Вы не можете редактировать чужой товар.")
    
    extra_context = {
        "title": "Редактировать товар",
        "h1": "Редактирование товара",
        "submit_button_text": "Сохранить",
    }
    
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES or None, instance=product)
        if form.is_valid():
            form.save()
            return redirect('blog:home_page')
    else:
        form = ProductForm(instance=product)
        
    context = {
        "form": form,
        **extra_context,
    }
    return render(request, 'blog/pages/post_form.html', context)


def post_remove_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.user != post.author:
        return render(request, 'blog/pages/not_allowed.html')

    if request.method == "POST":
        post.delete()
        return redirect("blog:post_list")

    return render(request, 'blog/pages/post_remove_confirm.html', {'post': post})


def product_remove_view(request, product_id):
    if not request.user.is_authenticated:
        return redirect('users:login')
    product = get_object_or_404(Product, id=product_id)

    if product.owner != request.user:
        raise Http404("Вы не можете удалить этот товар, так как вы не являетесь его владельцем.")
    product.delete()
    return redirect('blog:home_page')