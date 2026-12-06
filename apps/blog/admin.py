from django.contrib import admin
from django.db import models 
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.contrib.filters.admin import RangeNumericFilter, RangeDateFilter  
from unfold.contrib.forms.widgets import WysiwygWidget  
from django.utils.html import format_html
from django.urls import reverse
from .models import (Post, Category, ProductCategory, Product, Tag, Manufacturer, ProductTag, 
                    Comment, PostImage, ProductImage, PostModeration, ProductModeration, 
                    Order, OrderItem, ShippingAddress)

class BaseAdmin(ModelAdmin):
    formfield_overrides = {
        models.TextField: {"widget": WysiwygWidget}
    }

class ProductImageInline(TabularInline):
    model = ProductImage
    extra = 1

class PostImageInline(TabularInline):
    model = PostImage
    extra = 1

class OrderItemInline(TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'title', 'price', 'quantity', 'get_total_price')
    can_delete = False
    
    @admin.display(description="Сумма")
    def get_total_price(self, obj):
        if obj.price and obj.quantity:
            return f"{obj.price * obj.quantity} ₽"
        return "0 ₽"

    verbose_name = "Товар в заказе"
    verbose_name_plural = "Состав заказа"

class ShippingAddressInline(StackedInline):
    model = ShippingAddress
    extra = 0
    max_num = 1
    can_delete = False
    readonly_fields = ('postal_code', 'region', 'city', 'street', 'house', 'block', 'flat', 'full_address')
    
    fields = (
        ('postal_code', 'region', 'city'),
        ('street', 'house', 'block', 'flat'),
        ('full_address'),
    )
    verbose_name = "Адрес доставки"
    verbose_name_plural = "Адрес доставки"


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

@admin.register(Product)
class ProductAdmin(BaseAdmin):
    list_display = ('title', 'price', 'category', 'manufacturer', 'status', 'created_at')
    list_filter = ('status', 'category', 'manufacturer', ('price', RangeNumericFilter), ('created_at', RangeDateFilter))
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
    list_filter = ('status', 'author', ('created_at', RangeDateFilter))
    search_fields = ('title', 'text') 
    inlines = [PostImageInline]

@admin.register(Comment)
class CommentAdmin(BaseAdmin):
    list_display = ('author', 'post', 'created_at', 'text')
    list_filter = (('created_at', RangeDateFilter), 'author')
    search_fields = ('text', 'author__username', 'post__title')

@admin.register(PostModeration)
class PostModerationAdmin(BaseAdmin):
    list_display = ('title', 'author', 'created_at')
    list_filter = (('created_at', RangeDateFilter), 'author')
    search_fields = ('title', 'text')
    def get_queryset(self, request):
        return super().get_queryset(request).filter(status='draft')

@admin.register(ProductModeration)
class ProductModerationAdmin(BaseAdmin):
    list_display = ('title', 'owner', 'created_at')
    list_filter = (('created_at', RangeDateFilter), 'owner')
    search_fields = ('title', 'description')
    def get_queryset(self, request):
        return super().get_queryset(request).filter(status='pending')


@admin.register(Order)
class OrderAdmin(BaseAdmin):
    list_display = ('id', 'get_customer_info', 'get_address', 'get_items_count', 'total', 'status', 'created_at')
    list_filter = ('status', ('created_at', RangeDateFilter))
    search_fields = ('id', 'user__username', 'customer_name', 'customer_phone', 'shipping_address__full_address')
    inlines = [OrderItemInline, ShippingAddressInline]
    readonly_fields = ('created_at', 'total', 'get_customer_details')

    @admin.display(description="Покупатель")
    def get_customer_info(self, obj):
        url = reverse('admin:blog_order_change', args=[obj.id])
        
        name = getattr(obj, 'customer_name', '') or (obj.user.username if obj.user else "Гость")
        phone = getattr(obj, 'customer_phone', '')
        email = getattr(obj, 'customer_email', '') or (obj.user.email if obj.user else "")

        phone_html = f'<a href="tel:{phone}">{phone}</a><br>' if phone else ""
        
        return format_html(
            '<a href="{}" style="font-weight:bold; color: #0d6efd; text-decoration: underline;">{}</a><br>'
            '<span style="font-size: 12px;">{}</span>'
            '<span style="font-size: 12px; color: gray;">{}</span>',
            url, name, phone_html, email
        )

    @admin.display(description="Покупатель")
    def get_customer_details(self, obj):
        if obj.user:
            url = reverse('admin:auth_user_change', args=[obj.user.id])
            name = getattr(obj, 'customer_name', '') or obj.user.username
            return format_html('<a href="{}" target="_blank">Перейти в профиль: {}</a>', url, name)
        return "Гость"

    @admin.display(description="Адрес")
    def get_address(self, obj):
        try:
            addr = obj.shipping_address
            parts = [
                addr.city,
                addr.street,
                f"д. {addr.house}" if addr.house else "",
            ]
            clean_address = ", ".join([p for p in parts if p])
            return clean_address if clean_address else "Указан (нажмите для деталей)"
        except AttributeError:
            return "Не указан"

    @admin.display(description="Товаров")
    def get_items_count(self, obj):
        count = obj.items.count()
        if count == 0:
            return "Пусто"
        return f"{count} шт."