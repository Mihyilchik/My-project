from django.shortcuts import get_object_or_404, redirect, render
from .models import Category, Post, Product,  Tag
from .forms import PostForm, ProductForm
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView
from django.http import Http404



class HomePageView(ListView):
    model = Product
    template_name = 'blog/pages/index.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.filter(status='published')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context



class PostListView(ListView):
    model = Post
    template_name = 'blog/pages/post_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        return Post.objects.filter(status='published')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Добавляем категории, чтобы они не пропали со страницы списков постов
        context['categories'] = Category.objects.all()
        return context



class CategoryPostsView(ListView):
    context_object_name = 'posts'
    template_name = 'blog/pages/category_posts.html'

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['category_slug'])
        return self.category.posts.filter(status='published')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['categories'] = Category.objects.all()
        return context



def index(request):
    products = Product.objects.all()
    return render(request, 'blog/pages/index.html', {'products': products})


class TagPostsView(ListView):
    context_object_name = 'posts'
    template_name = 'blog/pages/tag_posts.html'

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['tag_slug'])
        return self.tag.posts.filter(status='published')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tag'] = self.tag
        # ЭТОЙ СТРОКИ НЕ БЫЛО НА ГИТХАБЕ (сохраняем меню категорий на месте):
        context['categories'] = Category.objects.all()
        return context
    

def post_detail_view(request, post_slug):
    post = get_object_or_404(Post, slug=post_slug)
    return render(request, 'blog/pages/post_detail.html', {'post': post})


@login_required
def post_add_view(request):
    form = PostForm(request.POST or None, request.FILES or None)

    if request.method == "POST":
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()

            tag_names = form.cleaned_data.get('tags_input')
            for tag_name in tag_names:
                tag, _ = Tag.objects.get_or_create(name=tag_name)
                post.tags.add(tag)

            return redirect('blog:post_detail', post_slug=post.slug)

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


def post_edit_view(request, post_slug):
    post = get_object_or_404(Post, slug=post_slug)
    
    if request.user != post.author:
        return render(request, 'blog/pages/not_allowed.html')
        
    extra_context = {
        "title": "Редактировать пост",
        "h1": "Редактирование поста",
        "submit_button_text": "Сохранить",
    }
    
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES or None, instance=post)
        if form.is_valid():
            form.save()

            post.tags.clear()
            tags_string = form.cleaned_data.get('tags_input')
            if tags_string:
                tag_names = [t.strip().lower() for t in tags_string.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, _ = Tag.objects.get_or_create(name=tag_name)
                    post.tags.add(tag)

            return redirect('blog:post_detail', post_slug=post.slug)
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
        form = ProductForm(request.POST or None, request.FILES or None, instance=product)
        if form.is_valid():
            product = form.save()
            tags_string = form.cleaned_data.get('tags_input')
            if tags_string:
                tag_names = [t.strip().lower() for t in tags_string.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, _ = Tag.objects.get_or_create(name=tag_name)
                    product.tags.add(tag)
            
            return redirect('blog:home_page')
    else:
        existing_tags = " ".join(tag.name for tag in product.tags.all())
        form = ProductForm(instance=product, initial={'tags_input': existing_tags})
        
    context = {
        "form": form,
        **extra_context,
    }
    return render(request, 'blog/pages/post_form.html', context)


def post_remove_view(request, post_slug):
    post = get_object_or_404(Post, slug=post_slug)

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


@login_required
def post_add_view(request):
    form = PostForm(request.POST or None, request.FILES or None)
    
    if request.method == "POST":
        if form.is_valid():
            post = form.save(commit=False)
            # ИСПРАВЛЕНО: Привязываем автора к правильному полю модели Post
            post.author = request.user  
            post.status = 'pending'
            post.save()

            tags_string = form.cleaned_data.get('tags_input')
            if tags_string:
                tag_names = [t.strip().lower() for t in tags_string.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, _ = Tag.objects.get_or_create(name=tag_name)
                    post.tags.add(tag)
            
            return redirect('blog:home_page')
            
    return render(
        request,
        'blog/pages/post_form.html',
        {
            "form": form,
            "title": "Добавить пост",
            "h1": "Новый post",
            "submit_button_text": "Отправить на модерацию",
        }
    )