from django.contrib import admin
from django.db import models 
from unfold.admin import ModelAdmin, TabularInline
from unfold.contrib.filters.admin import RangeNumericFilter, RangeDateFilter  
from unfold.contrib.forms.widgets import WysiwygWidget  
from .models import Post, Category, ProductCategory, Product, Tag, Manufacturer, ProductTag
from .models import Comment, PostImage, ProductImage, PostModeration, ProductModeration


class BaseAdmin(ModelAdmin):
    formfield_overrides = {
        models.TextField: {
            "widget": WysiwygWidget,
        }
    }

@admin.register(Category)
class CategoryAdmin(BaseAdmin): 
    list_display = ('name', 'slug')


@admin.register(ProductCategory)
class ProductCategoryAdmin(BaseAdmin):
    list_display = ('name', 'slug')


@admin.register(Manufacturer)
class ManufacturerAdmin(BaseAdmin):
    list_display = ('name', 'country', 'website')
    search_fields = ('name', 'country')


class ProductImageInline(TabularInline):
    model = ProductImage
    extra = 1


class PostImageInline(TabularInline):
    model = PostImage
    extra = 1


@admin.register(Product)
class ProductAdmin(BaseAdmin):
    list_display = ('title', 'price', 'category', 'manufacturer', 'status', 'created_at')
    list_filter = (
        'status',
        'category',
        'manufacturer',
        ('price', RangeNumericFilter),   
        ('created_at', RangeDateFilter),
    )
    search_fields = ('title', 'description')
    filter_horizontal = ('tags',)
    inlines = [ProductImageInline]


@admin.register(Tag)
class TagAdmin(BaseAdmin):
    list_display = ('name', 'slug')


@admin.register(ProductTag)
class ProductTagAdmin(BaseAdmin):
    list_display = ('name', 'slug')


@admin.register(Post)
class PostAdmin(BaseAdmin):
    list_display = ('title', 'author', 'status', 'created_at')
    list_filter = (
        'status',
        'author',
        ('created_at', RangeDateFilter),  
    )
    search_fields = ('title', 'text') 
    inlines = [PostImageInline]


@admin.register(Comment)
class CommentAdmin(BaseAdmin):
    list_display = ('author', 'post', 'created_at', 'text')
    list_filter = (
        ('created_at', RangeDateFilter), 
        'author',
    )
    search_fields = ('text', 'author__username', 'post__title')


@admin.register(PostModeration)
class PostModerationAdmin(BaseAdmin):
    list_display = ('title', 'author', 'created_at')
    list_filter = (
        ('created_at', RangeDateFilter),
        'author',
    )
    search_fields = ('title', 'text')

    def get_queryset(self, request):
        return super().get_queryset(request).filter(status='draft')


@admin.register(ProductModeration)
class ProductModerationAdmin(BaseAdmin):
    list_display = ('title', 'owner', 'created_at')
    list_filter = (
        ('created_at', RangeDateFilter), 
        'owner',
    )
    search_fields = ('title', 'description')

    def get_queryset(self, request):
        return super().get_queryset(request).filter(status='pending')
