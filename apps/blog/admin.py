from django.contrib import admin
from blog.models import Post
from .models import Product

admin.site.register(Post)
admin.site.register(Product)
