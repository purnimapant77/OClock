from django.contrib import admin
from .models import (
    Brand, Category, Product,
    Order, OrderItem, Payment,
    Cart, CartItem, NewsletterSubscriber
)
from .models import WebsiteVisit


# 1. BRAND ADMIN
@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


# 2. CATEGORY ADMIN

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


# 3. PRODUCT ADMIN
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'brand', 'category',
        'price', 'stock', 'is_active', 'is_featured'
    )
    list_filter = (
        'brand', 'category', 'is_active', 'is_featured'
    )
    search_fields = ('name', 'model_number')

# 4. ORDER ADMIN
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'full_name',
        'total_amount', 'status', 'created_at'
    )
    list_filter = ('status', 'created_at')
    search_fields = ('full_name', 'email', 'user__username')


# 5. ORDER ITEM ADMIN

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        'order', 'product', 'quantity',
        'unit_price', 'subtotal'
    )
    search_fields = ('product__name',)


# 6. PAYMENT ADMIN
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'order', 'payment_method',
        'amount', 'status', 'created_at'
    )
    list_filter = ('payment_method', 'status')
    search_fields = ('transaction_id', 'pidx')


# 7. CART ADMIN
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'updated_at')
    search_fields = ('user__username',)


# 8. CART ITEM ADMIN
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'added_at')
    search_fields = ('product__name', 'cart__user__username')


# 9. NEWSLETTER ADMIN
@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'is_active', 'subscribed_at')
    list_filter = ('is_active',)
    search_fields = ('email',)

admin.site.register(WebsiteVisit)