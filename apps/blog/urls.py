from django.urls import path
from apps.blog import views

app_name = 'blog'

urlpatterns = [
    path('', views.HomePageView.as_view(), name="home_page"),
    path('products/category/<slug:category_slug>/', views.HomePageView.as_view(), name="product_category_posts"),
    path('products/tag/<slug:tag_slug>/', views.ProductTagListView.as_view(), name="product_tag_posts"),
    path('login/', views.UserLoginView.as_view(), name="login"),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('posts/', views.PostListView.as_view(), name="post_list"),
    path('posts/category/<slug:category_slug>/', views.CategoryPostsView.as_view(), name="category_posts"),
    path('posts/tag/<slug:tag_slug>/', views.TagPostsView.as_view(), name="tag_posts"),
    path('posts/add/', views.PostAddView.as_view(), name="post_add"),
    path('posts/<slug:post_slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('posts/<slug:post_slug>/edit/', views.PostUpdateView.as_view(), name='post_edit'),
    path('posts/<int:post_id>/remove/', views.PostDeleteView.as_view(), name='post_remove'),
    path('products/<int:product_id>/edit/', views.ProductUpdateView.as_view(), name='product_edit'),
    path('products/<int:product_id>/remove/', views.ProductDeleteView.as_view(), name='product_remove'),
]
