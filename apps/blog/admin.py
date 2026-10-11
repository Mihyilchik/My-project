from django.contrib import admin
from .models import Post, Category, Product

admin.site.register(Post)
admin.site.register(Category)
admin.site.register(Product)