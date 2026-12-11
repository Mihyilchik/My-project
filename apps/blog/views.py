from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import AuthenticationForm
from .models import Post, Category, Product, ProductCategory, Tag, ProductTag, Comment, PostImage, ProductImage, Order, OrderItem, ShippingAddress
from .forms import ProductForm, PostForm, CommentForm
from django.db.models import F, Q
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.template.loader import render_to_string
from django.core.paginator import Paginator
from django.views.generic import TemplateView
import json
from apps.users.models import UserAddress
from django.views.decorators.csrf import csrf_exempt
from yookassa.domain.notification import WebhookNotificationFactory
from .payments import create_payment, check_payment_status


class HomePageView(ListView):
    model = Product
    template_name = 'blog/pages/index.html'
    context_object_name = 'products'
    paginate_by = 6

    def get_queryset(self):
        queryset = Product.objects.filter(status='published').select_related('category', 'owner').prefetch_related('tags', 'images')
        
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
        context['current_tag_slug'] = self.kwargs.get('tag_slug')
        
        if self.kwargs.get('category_slug'):
            context['current_category'] = get_object_or_404(ProductCategory, slug=self.kwargs.get('category_slug'))
        else:
            context['current_category'] = None
            
        context['current_tag'] = self.kwargs.get('tag_slug')
        context['page_obj'] = context['paginator'].get_page(self.request.GET.get('page'))
        
        context['query'] = self.request.GET.get('q', '')
        context['in_text'] = self.request.GET.get('in_text')
        context['in_tags'] = self.request.GET.get('in_tags')
        context['search_performed'] = 'q' in self.request.GET

        context['products_nav_mode'] = 'infinite'
        return context

    def get(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            html = render_to_string('blog/includes/product_cards.html', context, request=request)
            next_url = ''
            if context['page_obj'].has_next():
                query = request.GET.copy()
                query['page'] = context['page_obj'].next_page_number()
                next_url = '?' + query.urlencode()
            return JsonResponse({'html': html, 'next_url': next_url})
            
        return self.render_to_response(context)


class PostListView(ListView):
    model = Post
    template_name = 'blog/pages/post_list.html'
    context_object_name = 'posts'
    paginate_by = 5

    def get_queryset(self):
        queryset = Post.objects.filter(status='published').select_related('category', 'author').prefetch_related('tags', 'images')
        
        search_query = self.request.GET.get("q")
        if search_query:
            keywords = [word.strip() for word in search_query.split(",") if word.strip()]
            if keywords:
                main_condition = Q()
                for word in keywords:
                    word_condition = Q(title__iregex=word)
                    main_condition |= word_condition
                queryset = queryset.filter(main_condition).distinct()
                
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            self.category = get_object_or_404(Category, slug=category_slug)
            queryset = queryset.filter(category=self.category)
        else:
            self.category = None

        tag_slug = self.kwargs.get('tag_slug')
        if tag_slug:
            self.tag = get_object_or_404(Tag, slug=tag_slug)
            queryset = queryset.filter(tags=self.tag)
        else:
            self.tag = None
                
        queryset = queryset.annotate(
            rating=F('likes_count') - F('dislikes_count')
        )
        return queryset.order_by("-rating", "-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.category
        context['current_tag'] = getattr(self, 'tag', None)
        context['search_performed'] = 'q' in self.request.GET
        
        context['current_category_slug'] = self.category.slug if self.category else None
        context['current_tag_slug'] = self.tag.slug if self.tag else None

        context['posts_nav_mode'] = 'infinite'
        return context
    
    def get(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            html = render_to_string('blog/includes/post_cards.html', context, request=request)
            next_url = ''
            if context['page_obj'].has_next():
                query = request.GET.copy()
                query['page'] = context['page_obj'].next_page_number()
                next_url = '?' + query.urlencode()
            return JsonResponse({'html': html, 'next_url': next_url})
            
        return self.render_to_response(context)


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
        
        context['current_category_slug'] = None
        context['current_tag_slug'] = self.tag.slug

        context['products_nav_mode'] = 'infinite'
        return context

    def get(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            html = render_to_string('blog/includes/product_cards.html', context, request=request)
            next_url = ''
            if context['page_obj'].has_next():
                query = request.GET.copy()
                query['page'] = context['page_obj'].next_page_number()
                next_url = '?' + query.urlencode()
            return JsonResponse({'html': html, 'next_url': next_url})
        return self.render_to_response(context)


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
        if not product.owner_id:
            product.owner = self.request.user
        product.save()
        files = self.request.FILES.getlist('images')
        if files: 
            product.images.all().delete() 
            for f in files[:5]: 
                ProductImage.objects.create(product=product, image=f)
                
        if 'tags_input' in form.cleaned_data:
            product.tags.clear()
            tag_names = form.cleaned_data.get('tags_input', [])
            
            if tag_names:
                for tag_element in tag_names:
                    clean_tag_name = tag_element.replace('*', '').strip()
                    
                    if clean_tag_name:
                        tag, created = ProductTag.objects.get_or_create(name=clean_tag_name)
                        product.tags.add(tag)
        
        messages.success(self.request, 'Товар успешно обновлён!')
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
        
        context['current_category_slug'] = self.category.slug
        context['current_tag_slug'] = None

        context['posts_nav_mode'] = 'infinite'
        return context

    def get(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            html = render_to_string('blog/includes/post_cards.html', context, request=request)
            next_url = ''
            if context['page_obj'].has_next():
                query = request.GET.copy()
                query['page'] = context['page_obj'].next_page_number()
                next_url = '?' + query.urlencode()
            return JsonResponse({'html': html, 'next_url': next_url})
        return self.render_to_response(context)


class TagPostsView(ListView):
    model = Post
    template_name = 'blog/pages/post_list.html'
    context_object_name = 'posts'
    paginate_by = 5

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['tag_slug'])
        return Post.objects.filter(status='published', tags=self.tag).select_related('category', 'author').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['tag'] = self.tag
        
        context['current_category_slug'] = None
        context['current_tag_slug'] = self.tag.slug

        context['posts_nav_mode'] = 'infinite'
        return context

    def get(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            html = render_to_string('blog/includes/post_cards.html', context, request=request)
            next_url = ''
            if context['page_obj'].has_next():
                query = request.GET.copy()
                query['page'] = context['page_obj'].next_page_number()
                next_url = '?' + query.urlencode()
            return JsonResponse({'html': html, 'next_url': next_url})
        return self.render_to_response(context)


class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/pages/post_detail.html'
    context_object_name = 'post'
    slug_url_kwarg = 'post_slug'

    def get_queryset(self):
        return Post.objects.select_related('category', 'author').prefetch_related('tags', 'comments__author', 'images')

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

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        context = self.get_context_data(object=self.object)

        if request.headers.get('x-requested-with') == 'XMLHttpRequest' and request.GET.get('page'):
            comments_list = self.object.comments.filter(parent__isnull=True).select_related('author')
            for comment in comments_list:
                comment.all_replies = comment.get_all_descendants()
                
            paginator = Paginator(comments_list, 10) 
            page_number = request.GET.get('page')
            page_obj = paginator.get_page(page_number)
            
            html = render_to_string('blog/includes/comment_list.html', {'comments': page_obj, 'level': 0}, request=request)
            
            next_url = ''
            if page_obj.has_next():
                next_url = f'?page={page_obj.next_page_number()}'
                
            return JsonResponse({'html': html, 'next_url': next_url})
        return self.render_to_response(context)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        if self.request.user.is_authenticated:
            context['is_liked'] = self.object.liked_by_users.filter(id=self.request.user.id).exists()
            context['is_disliked'] = self.object.disliked_by_users.filter(id=self.request.user.id).exists()
        else:
            context['is_liked'] = False
            context['is_disliked'] = False
        comments_list = self.object.comments.filter(parent__isnull=True).select_related('author')
        
        for comment in comments_list:
            comment.all_replies = comment.get_all_descendants()
        
        paginator = Paginator(comments_list, 10) 
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context['comments'] = page_obj
        context['page_obj'] = page_obj 
        
        context['comments_nav_mode'] = 'infinite'
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('users:login')
        
        self.object = self.get_object()
        form = CommentForm(request.POST)
        
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = self.object
            comment.author = request.user
            comment.save()
            
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                root_comment = comment.get_root()
                html = render_to_string('blog/includes/single_comment.html', {'comment': comment}, request=request)
                return JsonResponse({'status': 'success', 'html': html, 'parent_id': root_comment.id})
                
            return redirect('blog:post_detail', post_slug=self.object.slug)
        
        context = self.get_context_data()
        context['comment_form'] = form
        return self.render_to_response(context)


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
        post = form.save(commit=False)
        if not post.author_id:
            post.author = self.request.user
        
        if self.request.resolver_match.url_name == 'post_edit':
            post.status = 'draft'
            
        post.save()
        files = form.cleaned_data.get('images', [])[:5]
        if files:
            post.image = files[0]
            post.save()
            for f in files:
                PostImage.objects.create(post=post, image=f)

        tag_names = form.cleaned_data.get('tags_input', [])
        if tag_names:
            post.tags.clear()
            for tag_element in tag_names:
                existing_tags = Tag.objects.filter(name=tag_element)
                if existing_tags.exists():
                    tag = existing_tags.first()
                else:
                    tag = Tag.objects.create(name=tag_element)
                post.tags.add(tag)
                        
        if self.request.resolver_match.url_name == 'post_edit':
            return redirect('blog:post_detail', post_slug=post.slug)
        return redirect(self.success_url)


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
        if 'tags_input' in context['form'].fields:
            context['form'].initial['tags_input'] = ", ".join([tag.name for tag in self.object.tags.all()])
        return context

    def form_valid(self, form):
        post = form.save(commit=False)
        if not post.author_id:
            post.author = self.request.user
        
        if self.request.resolver_match.url_name == 'post_edit':
            post.status = 'draft'
            
        post.save()
        files = form.cleaned_data.get('images', [])[:5]
        if files:
            post.images.all().delete()
            post.image = files[0]
            post.save()
            for f in files:
                PostImage.objects.create(post=post, image=f)

        tag_names = form.cleaned_data.get('tags_input', [])
        if tag_names:
            post.tags.clear()
            for tag_element in tag_names:
                existing_tags = Tag.objects.filter(name=tag_element)
                if existing_tags.exists():
                    tag = existing_tags.first()
                else:
                    tag = Tag.objects.create(name=tag_element)
                post.tags.add(tag)
                        
        if self.request.resolver_match.url_name == 'post_edit':
            return redirect('blog:post_detail', post_slug=post.slug)
        return redirect(self.success_url)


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

class CartView(TemplateView):
    template_name = 'blog/includes/cart.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['saved_address'] = None
        if self.request.user.is_authenticated:
            context['saved_address'] = UserAddress.objects.filter(
                profile__user=self.request.user
            ).first()
        return context

@require_POST
def post_like_toggle_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    user = request.user
    
    has_liked = post.liked_by_users.filter(id=user.id).exists()
    has_disliked = post.disliked_by_users.filter(id=user.id).exists()
    
    if has_liked:
        post.liked_by_users.remove(user)
        post.likes_count = max(0, post.likes_count - 1)
        has_liked = False
    else:
        post.liked_by_users.add(user)
        post.likes_count += 1
        has_liked = True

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
        post.disliked_by_users.remove(user)
        post.dislikes_count = max(0, post.dislikes_count - 1)
        has_disliked = False
    else:
        post.disliked_by_users.add(user)
        post.dislikes_count += 1
        has_disliked = True
        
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

@require_POST
def product_favorite_toggle_view(request, product_id):
    if not request.user.is_authenticated:
        return JsonResponse({
            'status': 'unauthorized',
            'message': 'Для добавления товаров в избранное необходимо войти в аккаунт.'
        }, status=401)
    
    product = get_object_or_404(Product, id=product_id)
    user = request.user
    
    if product.favorited_by.filter(id=user.id).exists():
        product.favorited_by.remove(user)
        is_favorited = False
        message = f'Товар "{product.title}" успешно удален из избранного.'
    else:
        product.favorited_by.add(user)
        is_favorited = True
        message = f'Товар "{product.title}" успешно добавлен в избранное.'
        
    return JsonResponse({
        'status': 'success',
        'is_favorited': is_favorited,
        'message': message
    })

@require_POST
def post_favorite_toggle_view(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({
            'status': 'unauthorized',
            'message': 'Для добавления постов в избранное необходимо войти в аккаунт.'
        }, status=401)
    
    post = get_object_or_404(Post, id=post_id)
    user = request.user
    
    if post.favorited_by.filter(id=user.id).exists():
        post.favorited_by.remove(user)
        is_favorited = False
        message = f'Пост "{post.title}" успешно удален из избранного.'
    else:
        post.favorited_by.add(user)
        is_favorited = True
        message = f'Пост "{post.title}" успешно добавлен в избранное.'
        
    return JsonResponse({
        'status': 'success',
        'is_favorited': is_favorited,
        'message': message
    })

@require_POST
def comment_delete_view(request, comment_id):
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=401)
    comment = get_object_or_404(Comment, id=comment_id)
    
    if comment.author != request.user:
        return JsonResponse({'status': 'error', 'message': 'Вы не можете удалить этот комментарий'}, status=403)
    
    comment.delete()
    return JsonResponse({'status': 'success'})

@require_POST
def start_payment_view(request):
    try:
        data = json.loads(request.body)
        amount = float(data.get('amount', 0))
        cart_items = data.get('items', [])
        address_data = data.get('address', {})
        
        if amount <= 0:
            return JsonResponse({'status': 'error', 'message': 'Неверная сумма'}, status=400)
        
        street = address_data.get('street', '').strip()
        house = address_data.get('house', '').strip()

        if not street or not house:
            return JsonResponse({'status': 'error', 'message': 'Адрес доставки должен обязательно содержать улицу и номер дома.'}, status=400)
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            total=amount,
            status='pending'
        )
        if request.user.is_authenticated:
            
            from apps.users.models import UserAddress
            user_addr, _ = UserAddress.objects.get_or_create(profile=request.user.profile)
            user_addr.full_address = address_data.get('full', '')
            user_addr.postal_code = address_data.get('postal_code', '')
            user_addr.region = address_data.get('region', '')
            user_addr.city = address_data.get('city', '')
            user_addr.street = street
            user_addr.house = house
            user_addr.block = address_data.get('block', '')
            user_addr.flat = address_data.get('flat', '')
            user_addr.geo_lat = address_data.get('lat') or None
            user_addr.geo_lon = address_data.get('lon') or None
            user_addr.save()

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product_id=item.get('id'),
                title=item.get('title', ''),
                price=item.get('price', 0),
                quantity=item.get('quantity', 1)
            )
        
        ShippingAddress.objects.create(
            order=order,
            full_address=address_data.get('full', ''),
            postal_code=address_data.get('postal_code', ''),
            region=address_data.get('region', ''),
            city=address_data.get('city', ''),
            street=street,
            house=house,
            block=address_data.get('block', ''), 
            flat=address_data.get('flat', ''),
            geo_lat=address_data.get('lat') or None,
            geo_lon=address_data.get('lon') or None
        )
        
        return_url = request.build_absolute_uri(reverse('blog:payment_success') + f'?order_id={order.id}')
        
        payment = create_payment(
            amount=amount,
            description=f"Заказ №{order.id}",
            return_url=return_url,
            metadata={'order_id': str(order.id), 'address': address_data.get('full', '')[:512]}
        )
        
        if payment and payment.confirmation.confirmation_url:
            order.payment_id = payment.id
            order.save()
            return JsonResponse({'status': 'success', 'url': payment.confirmation.confirmation_url})
        else:
            order.status = 'cancelled'
            order.save()
            return JsonResponse({'status': 'error', 'message': 'Ошибка создания платежа'}, status=500)
            
    except Exception as e:
        print(f"Ошибка: {e}")
        return JsonResponse({'status': 'error', 'message': 'Внутренняя ошибка сервера'}, status=400)

def payment_success_view(request):
    order_id = request.GET.get('order_id')
    order = None
    if order_id:
        order = Order.objects.filter(id=order_id).first()
        
        if order and order.status == 'pending' and order.payment_id:
            real_status = check_payment_status(order.payment_id)
            if real_status == 'succeeded':
                order.status = 'paid'
                order.save()
                print(f"Статус заказа №{order.id} обновлен на 'Оплачен'!")
                
    return render(request, 'blog/pages/payment_success.html', {'order': order})

@csrf_exempt
def payment_webhook_view(request):
    if request.method == 'POST':
        try:
            event_json = json.loads(request.body)
            notification = WebhookNotificationFactory().create(event_json)
            if notification.event == 'payment.succeeded':
                payment_id = notification.object.id
                order = Order.objects.filter(payment_id=payment_id).first()
                if order:
                    order.status = 'paid'
                    order.save()
                    print(f"Заказ №{order.id} успешно оплачен!")
                    
            return HttpResponse(status=200)
        except Exception as e:
            print(f"Ошибка вебхука: {e}")
            return HttpResponse(status=400)
    return HttpResponse(status=405)