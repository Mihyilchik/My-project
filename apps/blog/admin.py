from django.contrib import admin
from .models import Post, Category, ProductCategory, Product, Tag, Manufacturer, ProductTag, Comment, PostImage, ProductImage

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')

@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')

@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'website')
    search_fields = ('name', 'country')

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1 

class PostImageInline(admin.TabularInline):
    model = PostImage
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'category', 'manufacturer', 'status', 'created_at')
    list_filter = ('status', 'category', 'manufacturer')
    search_fields = ('title', 'description')
    filter_horizontal = ('tags',)
    inlines = [ProductImageInline] 

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')

@admin.register(ProductTag)
class ProductTagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'status', 'created_at')
    inlines = [PostImageInline]

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'post', 'created_at', 'text')
    list_filter = ('created_at', 'author')
    search_fields = ('text', 'author__username', 'post__title')