from django.contrib import admin
from django import forms
from django.utils.safestring import mark_safe
from django.db import models
import re
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.contrib.filters.admin import RangeNumericFilter, RangeDateFilter
from unfold.contrib.forms.widgets import WysiwygWidget
from django.utils.html import format_html
from django.urls import reverse
from .models import (
    Post, Category, ProductCategory, Product, Tag, Manufacturer, ProductTag,
    Comment, PostImage, ProductImage, PostModeration, ProductModeration,
    Order, OrderItem, ShippingAddress,
)


class BaseAdmin(ModelAdmin):
    formfield_overrides = {
        models.TextField: {"widget": WysiwygWidget}
    }


class ProductImageInline(StackedInline):
    model = ProductImage
    extra = 1
    max_num = 5

class PostImageInline(TabularInline):
    model = PostImage
    extra = 1
    max_num = 5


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


class ShippingAddressInline(StackedInline):
    model = ShippingAddress
    extra = 0
    max_num = 1
    can_delete = False
    readonly_fields = (
        'postal_code', 'region', 'city', 'street', 'house',
        'block', 'flat', 'full_address'
    )
    fields = (
        ('postal_code', 'region', 'city'),
        ('street', 'house', 'block', 'flat'),
        ('full_address'),
    )


class TagifyWidget(forms.TextInput):
    class Media:
        css = {'all': ('https://cdn.jsdelivr.net/npm/@yaireo/tagify/dist/tagify.css',)}
        js = ('https://cdn.jsdelivr.net/npm/@yaireo/tagify/dist/tagify.min.js',)

    def render(self, name, value, attrs=None, renderer=None):
        if attrs is None:
            attrs = {}
        if 'id' not in attrs:
            attrs['id'] = f'id_{name}'

        html = super().render(name, value, attrs, renderer)

        script = f"""
        <script>
        (function() {{
            var initTagify = function() {{
                var input = document.getElementById('{attrs['id']}');
                if (input && !input.classList.contains('tagify-initialized') && window.Tagify) {{
                    input.classList.add('tagify-initialized');
                    new Tagify(input, {{
                        originalInputValueFormat: valuesArr => valuesArr.map(item => item.value).join(',')
                    }});
                }}
            }};
            document.addEventListener('DOMContentLoaded', initTagify);
            setTimeout(initTagify, 500);
        }})();
        </script>
        """
        return mark_safe(html + script)


class ProductAdminForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        label="Теги",
        help_text="Введите тег и нажмите Enter (или запятую)",
        widget=TagifyWidget(attrs={
            'class': 'vTextField',
            'placeholder': 'Например: молоко, завтрак'
        })
    )

    class Meta:
        model = Product
        exclude = ('tags',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['tags_input'].initial = ", ".join(
                t.name for t in self.instance.tags.all()
            )


class PostAdminForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        label="Теги",
        help_text="Введите тег и нажмите Enter (или запятую)",
        widget=TagifyWidget(attrs={
            'class': 'vTextField',
            'placeholder': 'Например: новости, технологии'
        })
    )

    class Meta:
        model = Post
        exclude = ('tags', 'image')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['tags_input'].initial = ", ".join(
                t.name for t in self.instance.tags.all()
            )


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
    form = ProductAdminForm
    list_display = ('title', 'price', 'category', 'manufacturer', 'status', 'created_at')
    list_filter = (
        'status', 'category', 'manufacturer',
        ('price', RangeNumericFilter),
        ('created_at', RangeDateFilter),
    )
    search_fields = ('title', 'description')
    inlines = [ProductImageInline]
    readonly_fields = ('created_at', 'likes_count', 'dislikes_count', 'views')

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

        obj = form.instance
        tags_str = (form.cleaned_data.get('tags_input') or '').strip()
        obj.tags.clear()
        if tags_str:
            tag_names = [t.strip().lower() for t in re.split(r'[,\s]+', tags_str) if t.strip()]
            for name in tag_names:
                tag, _ = ProductTag.objects.get_or_create(name=name)
                obj.tags.add(tag)


@admin.register(Tag)
class TagAdmin(BaseAdmin):
    list_display = ('name', 'slug')


@admin.register(ProductTag)
class ProductTagAdmin(BaseAdmin):
    list_display = ('name', 'slug')


@admin.register(Post)
class PostAdmin(BaseAdmin):
    form = PostAdminForm
    list_display = ('title', 'author', 'status', 'created_at')
    list_filter = ('status', 'author', ('created_at', RangeDateFilter))
    search_fields = ('title', 'text')
    inlines = [PostImageInline]

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

        obj = form.instance
        tags_str = (form.cleaned_data.get('tags_input') or '').strip()
        obj.tags.clear()
        if tags_str:
            tag_names = [t.strip().lower() for t in re.split(r'[,\s]+', tags_str) if t.strip()]
            for name in tag_names:
                tag, _ = Tag.objects.get_or_create(name=name)
                obj.tags.add(tag)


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
    list_display = (
        'id', 'get_customer_info', 'get_address',
        'get_items_count', 'total', 'status', 'created_at'
    )
    list_filter = ('status', ('created_at', RangeDateFilter))
    search_fields = (
        'id', 'user__username', 'customer_name', 'customer_phone',
        'shipping_address__full_address',
    )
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
            parts = [addr.city, addr.street, f"д. {addr.house}" if addr.house else ""]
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