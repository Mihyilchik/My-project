from django.urls import path
from apps.blog import views

app_name = 'blog'

urlpatterns = [
    path('', views.HomePageView.as_view(), name="home_page"),
    path('products/category/<slug:category_slug>/', views.HomePageView.as_view(), name="product_category_posts"),
    path('products/tag/<slug:tag_slug>/', views.ProductTagListView.as_view(), name="product_tag_posts"),
    path('posts/', views.PostListView.as_view(), name="post_list"),
    path('posts/category/<slug:category_slug>/', views.PostListView.as_view(), name="category_posts"),
    path('posts/tag/<slug:tag_slug>/', views.PostListView.as_view(), name="tag_posts"),
    path('posts/add/', views.PostAddView.as_view(), name="post_add"),
    path('posts/<slug:post_slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('products/<int:product_id>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('posts/<slug:post_slug>/edit/', views.PostUpdateView.as_view(), name='post_edit'),
    path('posts/<int:post_id>/remove/', views.PostDeleteView.as_view(), name='post_remove'),
    path('products/<int:product_id>/edit/', views.ProductUpdateView.as_view(), name='product_edit'),
    path('products/<int:product_id>/remove/', views.ProductDeleteView.as_view(), name='product_remove'),
    path('posts/<int:post_id>/like/', views.post_like_toggle_view, name="post_like"),
    path('posts/<int:post_id>/dislike/', views.post_dislike_toggle_view, name="post_dislike"),
    path('products/<int:product_id>/favorite/', views.product_favorite_toggle_view, name="product_favorite_toggle"),
    path('posts/<int:post_id>/favorite/', views.post_favorite_toggle_view, name="post_favorite_toggle"),
    path('comment/<int:comment_id>/delete/', views.comment_delete_view, name='comment_delete'),
    path('cart/', views.CartView.as_view(), name='cart_view'),
    path('payment/start/', views.start_payment_view, name='start_payment'),
    path('payment/success/', views.payment_success_view, name='payment_success'),
    path('payment/webhook/', views.payment_webhook_view, name='payment_webhook'),
]
