from django.contrib import admin
from .models import Post, Category, Product, Tag

admin.site.register(Post)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Tag)