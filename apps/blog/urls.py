from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    path("", views.index, name="home_page"),
    path('posts/', views.post_list_view, name="post_list"),
    path('posts/<int:post_id>/', views.post_detail_view, name='post_detail'),
    path('posts/add/', views.post_add_view, name='post_add'),
    path('posts/<int:post_id>/edit/', views.post_edit_view, name="post_edit"),
    path('posts/<int:post_id>/remove/', views.post_remove_view, name="post_remove"),
    path('products/<int:product_id>/edit/', views.product_edit_view, name="product_edit"),
    path('products/<int:product_id>/remove/', views.product_remove_view, name="product_remove"),

]