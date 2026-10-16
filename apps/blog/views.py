from django.shortcuts import get_object_or_404, redirect, render 
from .models import Category, Post, Product, Tag, ProductCategory
from .forms import PostForm, ProductForm
from django.db.models import Q
from django.views.generic import ListView, DetailView, CreateView
from django.http import Http404
from django.contrib.auth.mixins import LoginRequiredMixin



class HomePageView(ListView):
    model = Product
    template_name = 'blog/pages/index.html'
    context_object_name = 'products'

    def get_queryset(self):
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            category = get_object_or_404(ProductCategory, slug=category_slug)
            return Product.objects.filter(status='published', category=category)
        return Product.objects.filter(status='published')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product_categories'] = ProductCategory.objects.all() 
        context['current_category_slug'] = self.kwargs.get('category_slug') 
        return context

class PostListView(ListView):
    model = Post
    template_name = 'blog/pages/post_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        return Post.objects.filter(status='published')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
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
        context['categories'] = Category.objects.all()
        return context


class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/pages/post_detail.html'
    context_object_name = 'post'
    slug_url_kwarg = 'post_slug'
    slug_field = 'slug'

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Post.objects.filter(
                Q(status='published') | Q(author=self.request.user)
            )
        return Post.objects.filter(status='published')

class PostAddView(LoginRequiredMixin, CreateView):
    form_class = PostForm
    template_name = 'blog/pages/post_form.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "title": "Добавить пост",
            "h1": "Новый пост",
            "submit_button_text": "Отправить на модерацию",
        })
        return context

    def form_valid(self, form):
        post = form.save(commit=False)
        post.author = self.request.user
        post.status = 'pending'
        post.save()

        tags_string = form.cleaned_data.get('tags_input')
        if tags_string:
            tag_names = [t.strip().lower() for t in tags_string.split(',') if t.strip()]
            for tag_name in tag_names:
                tag, _ = Tag.objects.get_or_create(name=tag_name)
                post.tags.add(tag)

        return redirect('blog:home_page')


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
        form = PostForm(request.POST or None, request.FILES or None, instance=post)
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
        existing_tags = ",".join(tag.name for tag in product.tags.all())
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
