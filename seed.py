
import os
import django
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from store.models import (
    Brand, Category, Product,
    Order, OrderItem, Payment,
    Cart, CartItem, NewsletterSubscriber
)


# Sample watch data
data = [
    ('Casio', 'Digital', 'F-91W', Decimal('2000.00')),
    ('Titan', 'Analog', 'Neo', Decimal('4500.00')),
    ('Fossil', 'Luxury', 'Grant', Decimal('15000.00')),
    ('Seiko', 'Automatic', 'Seiko 5', Decimal('25000.00')),
    ('Fastrack', 'Smartwatch', 'Reflex', Decimal('3500.00')),
]


for i, (brand_name, category_name, model, price) in enumerate(data, 1):

    # Create Brand
    brand, _ = Brand.objects.get_or_create(
        name=brand_name,
        defaults={'slug': brand_name.lower()}
    )

    # Create Category
    category, _ = Category.objects.get_or_create(
        name=category_name,
        defaults={'slug': category_name.lower()}
    )

    # Create Product
    product, _ = Product.objects.get_or_create(
        brand=brand,
        model_number=model,
        defaults={
            'category': category,
            'name': f'{brand_name} {model}',
            'price': price,
            'stock': 10
        }
    )

    # Create Customer
    user, new = User.objects.get_or_create(
        username=f'customer{i}',
        defaults={
            'email': f'customer{i}@example.com'
        }
    )

    if new:
        user.set_password('test12345')
        user.save()

    # Create Cart
    cart, _ = Cart.objects.get_or_create(user=user)

    # Add Product to Cart
    CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': 1}
    )

    # Create Order
    order, _ = Order.objects.get_or_create(
        user=user,
        defaults={
            'full_name': f'Customer {i}',
            'email': user.email,
            'phone': f'980000000{i}',
            'shipping_address': 'Kathmandu',
            'subtotal': price,
            'shipping_fee': Decimal('100.00'),
            'total_amount': price + Decimal('100.00')
        }
    )

    # Create Order Item
    OrderItem.objects.get_or_create(
        order=order,
        product=product,
        defaults={
            'quantity': 1,
            'unit_price': price,
            'subtotal': price
        }
    )

    # Create Payment
    Payment.objects.get_or_create(
        order=order,
        defaults={
            'payment_method': 'COD',
            'amount': order.total_amount
        }
    )

    # Create Newsletter Subscriber
    NewsletterSubscriber.objects.get_or_create(
        email=user.email
    )


print("Sample data inserted successfully!")
