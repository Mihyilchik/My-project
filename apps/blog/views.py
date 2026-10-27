from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import AuthenticationForm
from .models import Post, Category, Product, ProductCategory, Tag, ProductTag
from .forms import ProductForm, PostForm
from django.db.models import F, Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Count
from django.db.models.functions import Coalesce



class HomePageView(ListView):
    model = Product
    template_name = 'blog/pages/index.html'
    context_object_name = 'products'
    paginate_by = 6

    def get_queryset(self):
        queryset = Product.objects.filter(status='published').select_related('category', 'owner').prefetch_related('tags')
        
        search_query = self.request.GET.get("q")
        if search_query:
            keywords = [word.strip() for word in search_query.split(",") if word.strip()]
            if keywords:
                main_condition = Q()
                for word in keywords:
                    word_condition = Q(title__iregex=word)
                    if self.request.GET.get("in_text") == "on":
                        word_condition |= Q(description__iregex=word)
                    if self.request.GET.get("in_tags") == "on":
                        word_condition |= Q(tags__name__iregex=word)
                    main_condition |= word_condition
                queryset = queryset.filter(main_condition).distinct()
                
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            category = get_object_or_404(ProductCategory, slug=category_slug)
            queryset = queryset.filter(category=category)
            
        tag_slug = self.kwargs.get('tag_slug')
        if tag_slug:
            queryset = queryset.filter(tags__slug=tag_slug)
            
        queryset = queryset.annotate(
            rating=F('likes_count') - F('dislikes_count')
        )
        
        return queryset.order_by("-rating", "-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product_categories'] = ProductCategory.objects.all()
        context['current_category_slug'] = self.kwargs.get('category_slug')
        context['current_tag'] = self.kwargs.get('tag_slug')
        context['page_obj'] = context['paginator'].get_page(self.request.GET.get('page'))
        
        context['query'] = self.request.GET.get('q', '')
        context['in_text'] = self.request.GET.get('in_text')
        context['in_tags'] = self.request.GET.get('in_tags')
        context['search_performed'] = 'q' in self.request.GET
        
        return context


class PostListView(ListView):
    model = Post
    template_name = 'blog/pages/post_list.html'
    context_object_name = 'posts'
    paginate_by = 5

    def get_queryset(self):
        queryset = Post.objects.filter(status='published').select_related('category', 'author').prefetch_related('tags')
        
        search_query = self.request.GET.get("q")
        if search_query:
            keywords = [word.strip() for word in search_query.split(",") if word.strip()]
            if keywords:
                main_condition = Q()
                for word in keywords:
                    word_condition = Q(title__iregex=word)
                    if self.request.GET.get("in_text") == "on":
                        word_condition |= Q(description__iregex=word)
                    if self.request.GET.get("in_tags") == "on":
                        word_condition |= Q(tags__name__iregex=word)
                    main_condition |= word_condition
                queryset = queryset.filter(main_condition).distinct()
                
        queryset = queryset.annotate(
            rating=F('likes_count') - F('dislikes_count')
        )
        
        return queryset.order_by("-rating", "-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['search_performed'] = 'q' in self.request.GET
        return context


class ProductTagListView(ListView):
    model = Product
    template_name = 'blog/pages/index.html'
    context_object_name = 'products'
    paginate_by = 6

    def get_queryset(self):
        self.tag = get_object_or_404(ProductTag, slug=self.kwargs.get('tag_slug'))
        return Product.objects.filter(status='published', tags=self.tag).select_related('category', 'owner').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product_categories'] = ProductCategory.objects.all()
        context['current_tag'] = self.tag
        context['page_obj'] = context['paginator'].get_page(self.request.GET.get('page'))
        return context



class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'blog/pages/product_form.html'
    pk_url_kwarg = 'product_id'
    success_url = reverse_lazy('blog:home_page')

    def test_func(self):
        product = self.get_object()
        return product.owner == self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "title": "Редактировать товар",
            "h1": "Редактировать товар",
            "submit_button_text": "Сохранить"
        })
        return context

    def get_initial(self):
        initial = super().get_initial()
        product = self.get_object()
        initial['tags_input'] = ", ".join([tag.name for tag in product.tags.all()])
        return initial

    def form_valid(self, form):
        product = form.save(commit=False)
        product.save()
        product.tags.clear()
        tags_string = form.cleaned_data.get('tags_input')
        if tags_string:
            tag_names = [t.strip().lower() for t in tags_string.split(',') if t.strip()]
            for tag_name in tag_names:
                tag, _ = ProductTag.objects.get_or_create(name=tag_name)
                product.tags.add(tag)
        return redirect('blog:home_page')


class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Product
    template_name = 'blog/pages/product_remove_confirm.html'
    pk_url_kwarg = 'product_id'
    success_url = reverse_lazy('blog:home_page')

    def test_func(self):
        product = self.get_object()
        return product.owner == self.request.user


class CategoryPostsView(ListView):
    model = Post
    template_name = 'blog/pages/post_list.html'
    context_object_name = 'posts'
    paginate_by = 5

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['category_slug'])
        return Post.objects.filter(status='published', category=self.category).select_related('category', 'author').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.category
        return context


class TagPostsView(ListView):
    model = Post
    template_name = 'blog/pages/post_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['tag_slug'])
        return Post.objects.filter(status='published', tags=self.tag).select_related('category', 'author').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['tag'] = self.tag
        return context


class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/pages/post_detail.html'
    context_object_name = 'post'
    slug_url_kwarg = 'post_slug'

    def get_queryset(self):
        return Post.objects.select_related('category', 'author').prefetch_related('tags')

    def get_object(self, queryset=None):
        post = super().get_object(queryset)
        
        user = self.request.user
        session_key = f'post_{post.id}_viewed'
        
        if not self.request.session.get(session_key, False) and post.author != user:
            Post.objects.filter(id=post.id).update(views=F("views") + 1)
            post.views += 1
            self.request.session[session_key] = True
            
        if user.is_authenticated and user != post.author:
            post.viewed_by_users.add(user)
            
        return post


class ProductDetailView(DetailView):
    model = Product
    template_name = 'blog/pages/product_detail.html' 
    context_object_name = 'product'
    pk_url_kwarg = 'product_id'

    def get_queryset(self):
        return Product.objects.select_related('category', 'owner').prefetch_related('tags')

    def get_object(self, queryset=None):
        product = super().get_object(queryset)
        user = self.request.user
        session_key = f'product_{product.id}_viewed'
        
        if not self.request.session.get(session_key, False) and product.owner != user:
            Product.objects.filter(id=product.id).update(views=F("views") + 1)
            product.views += 1
            self.request.session[session_key] = True
        if user.is_authenticated and user != product.owner:
            product.viewed_by_users.add(user)
            
        return product


class PostAddView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/pages/post_form.html'
    success_url = reverse_lazy('blog:post_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['submit_button_text'] = "Отправить на модерацию"
        return context

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/pages/post_form.html'
    slug_url_kwarg = 'post_slug'

    def test_func(self):
        post = self.get_object()
        return post.author == self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "title": "Редактировать пост",
            "h1": "Редактирование поста",
            "submit_button_text": "Сохранить"
        })
        if 'tags_input' in context['form'].fields and hasattr(self.object, 'tags'):
            context['form'].fields['tags_input'].initial = ", ".join([tag.name for tag in self.object.tags.all()])
        return context

    def form_valid(self, form):
        post = form.save(commit=False)
        post.status = 'draft'
        post.save()
        if 'tags_input' in form.cleaned_data:
            if hasattr(post, 'tags'):
                post.tags.clear()
            tags_string = form.cleaned_data.get('tags_input')
            if tags_string:
                tag_names = [t.strip().lower() for t in tags_string.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, _ = Tag.objects.get_or_create(name=tag_name)
                    post.tags.add(tag)
        return redirect('blog:post_detail', post_slug=post.slug)


class PostDeleteView(DeleteView):
    model = Post
    pk_url_kwarg = 'post_id'
    template_name = 'blog/pages/post_remove_confirm.html'
    context_object_name = 'post'
    success_url = reverse_lazy('blog:post_list')

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()
        if request.user != self.object.author:
            from django.shortcuts import render
            return render(request, 'blog/pages/not_allowed.html')
        return super().dispatch(request, *args, **kwargs)


class UserLoginView(LoginView):
    template_name = 'users/pages/login.html'
    authentication_form = AuthenticationForm

    def get_success_url(self):
        next_url = self.request.GET.get('next')
        if next_url:
            return next_url
        return reverse_lazy('users:profile', kwargs={'username': self.request.user.username})


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('blog:home_page')
    http_method_names = ['get', 'post']

@require_POST
def post_like_toggle_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    user = request.user
    
    has_liked = post.liked_by_users.filter(id=user.id).exists()
    has_disliked = post.disliked_by_users.filter(id=user.id).exists()
    
    if has_liked:
        # Пользователь нажал на лайк, который уже стоял -> Убираем лайк
        post.liked_by_users.remove(user)
        post.likes_count = max(0, post.likes_count - 1)
        has_liked = False
    else:
        # Пользователь ставит новый лайк
        post.liked_by_users.add(user)
        post.likes_count += 1
        has_liked = True
        
        # Если до этого стоял дизлайк -> Гасим его и уменьшаем счетчик дизлайков
        if has_disliked:
            post.disliked_by_users.remove(user)
            post.dislikes_count = max(0, post.dislikes_count - 1)
            has_disliked = False
            
    post.save()
    return JsonResponse({
        'likes_count': post.likes_count,
        'dislikes_count': post.dislikes_count,
        'has_liked': has_liked,
        'has_disliked': has_disliked,
    })

@require_POST
def post_dislike_toggle_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    user = request.user
    
    has_disliked = post.disliked_by_users.filter(id=user.id).exists()
    has_liked = post.liked_by_users.filter(id=user.id).exists()
    
    if has_disliked:
        # Пользователь нажал на дизлайк, который уже стоял -> Убираем дизлайк
        post.disliked_by_users.remove(user)
        post.dislikes_count = max(0, post.dislikes_count - 1)
        has_disliked = False
    else:
        # Пользователь ставит новый дизлайк
        post.disliked_by_users.add(user)
        post.dislikes_count += 1
        has_disliked = True
        
        # Если до этого стоял лайк -> Гасим его и уменьшаем счетчик лайков
        if has_liked:
            post.liked_by_users.remove(user)
            post.likes_count = max(0, post.likes_count - 1)
            has_liked = False
            
    post.save()
    return JsonResponse({
        'dislikes_count': post.dislikes_count,
        'likes_count': post.likes_count,
        'has_disliked': has_disliked,
        'has_liked': has_liked,
    })
