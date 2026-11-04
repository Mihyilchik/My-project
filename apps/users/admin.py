from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'site_products_nav', 'site_posts_nav', 'profile_products_nav', 'profile_posts_nav')
