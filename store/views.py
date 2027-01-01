
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Case, When, Value, IntegerField
from django.db import transaction
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator

from .models import (
    Product, Brand, Category,
    Cart, CartItem,
    Order, OrderItem, Payment,
    NewsletterSubscriber
)

from django.contrib.auth import login as auth_login
from django.contrib.auth.views import LoginView, LogoutView
from .forms import CustomerRegistrationForm

from django.contrib.auth.decorators import login_required

from django.http import JsonResponse

import re
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from django.core.mail import send_mail


def home(request):
    products = Product.objects.filter(
        is_active=True
    ).select_related(
        'brand', 'category'
    ).order_by('-created_at')[:8]

    featured_products = Product.objects.filter(
        is_active=True,
        is_featured=True
    ).select_related(
        'brand', 'category'
    ).order_by('-created_at')

    brands = Brand.objects.filter(
        is_active=True
    ).order_by('name')

    search_query = request.GET.get('q', '').strip()
    search_results = Product.objects.none()

    if search_query:
        search_results = Product.objects.filter(
            Q(name__icontains=search_query) |
            Q(brand__name__icontains=search_query),
            is_active=True
        ).select_related(
            'brand', 'category'
        ).order_by('name')

    categories = Category.objects.filter(
        is_active=True
    ).order_by('name')

    context = {
        'products': products,
        'featured_products': featured_products,
        'brands': brands,
        'search_query': search_query,
        'search_results': search_results,
        'categories': categories,
    }

    return render(request, 'store/home.html', context)


def shop(request):
    products = Product.objects.filter(
        is_active=True
    ).select_related(
        'brand', 'category'
    )

    brands = Brand.objects.filter(
        is_active=True
    ).order_by('name')

    categories = Category.objects.filter(
        is_active=True
    ).order_by('name')

    selected_brands = request.GET.getlist('brand')

    if selected_brands:
        products = products.filter(
            brand__id__in=selected_brands
        )

    selected_categories = request.GET.getlist('category')

    if selected_categories:
        products = products.filter(
            category__id__in=selected_categories
        )

    price = request.GET.get('price', 'all')

    if price == '10000':
        products = products.filter(price__lt=10000)
    elif price == '20000':
        products = products.filter(
            price__gte=10000, price__lte=20000
        )
    elif price == '40000':
        products = products.filter(
            price__gt=20000, price__lte=40000
        )
    elif price == 'above':
        products = products.filter(price__gt=40000)

    sort = request.GET.get('sort', 'name')

    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')
    else:
        products = products.order_by('name')

    paginator = Paginator(products, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'products': page_obj,
        'page_obj': page_obj,
        'brands': brands,
        'categories': categories,
        'selected_brands': selected_brands,
        'selected_categories': selected_categories,
        'selected_price': price,
        'selected_sort': sort,
    }

    return render(request, 'store/shop.html', context)


def product_detail(request, product_id):
    product = get_object_or_404(
        Product.objects.select_related('brand', 'category'),
        id=product_id,
        is_active=True
    )

    # Handle Add to Cart
    if request.method == 'POST':

        action = request.POST.get('action')

        if action == 'add_to_cart':

            # Customer must be logged in
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())

            # Read and validate quantity
            try:
                quantity = int(request.POST.get('quantity', 1))
            except (ValueError, TypeError):
                messages.error(request, 'Please enter a valid quantity.')
                return redirect('product_detail', product_id=product.id)

            if quantity < 1:
                messages.error(request, 'Quantity must be at least 1.')
                return redirect('product_detail', product_id=product.id)

            with transaction.atomic():

                # Lock the product while checking stock
                product = Product.objects.select_for_update().get(
                    id=product_id,
                    is_active=True
                )

                if product.stock < 1:
                    messages.error(
                        request,
                        'Sorry, this product is currently out of stock.'
                    )
                    return redirect(
                        'product_detail',
                        product_id=product.id
                    )

                if quantity > product.stock:
                    messages.error(
                        request,
                        f'Only {product.stock} item(s) are currently available.'
                    )
                    return redirect(
                        'product_detail',
                        product_id=product.id
                    )

                # Find or create the customer's cart
                cart, created = Cart.objects.get_or_create(
                    user=request.user
                )

                # Find or create the cart item
                cart_item, item_created = CartItem.objects.get_or_create(
                    cart=cart,
                    product=product,
                    defaults={'quantity': quantity}
                )

                if not item_created:

                    new_quantity = cart_item.quantity + quantity

                    if new_quantity > product.stock:
                        messages.error(
                            request,
                            f'Your cart already contains {cart_item.quantity}. '
                            f'Only {product.stock} item(s) are available in total.'
                        )
                        return redirect(
                            'product_detail',
                            product_id=product.id
                        )

                    cart_item.quantity = new_quantity
                    cart_item.save(update_fields=['quantity'])

            messages.success(
                request,
                f'{product.name} has been added to your cart.'
            )

            return redirect(
                'product_detail',
                product_id=product.id
            )

        elif action == 'buy_now':
            messages.info(
                request,
                'Buy Now will be available after we complete checkout.'
            )
            return redirect(
                'product_detail',
                product_id=product.id
            )

    # Related watches: same brand/category first
    related_products = list(
        Product.objects.filter(
            is_active=True
        ).exclude(
            id=product.id
        ).filter(
            Q(brand=product.brand) |
            Q(category=product.category)
        ).select_related(
            'brand', 'category'
        ).annotate(
            priority=Case(
                When(
                    brand=product.brand,
                    category=product.category,
                    then=Value(1)
                ),
                When(
                    brand=product.brand,
                    then=Value(2)
                ),
                When(
                    category=product.category,
                    then=Value(3)
                ),
                default=Value(4),
                output_field=IntegerField()
            )
        ).order_by(
            'priority', '-created_at'
        )[:4]
    )

    # Fill remaining spaces with other active watches
    if len(related_products) < 4:

        existing_ids = [item.id for item in related_products]
        existing_ids.append(product.id)

        extra_products = Product.objects.filter(
            is_active=True
        ).exclude(
            id__in=existing_ids
        ).select_related(
            'brand', 'category'
        ).order_by('-created_at')[
            :4 - len(related_products)
        ]

        related_products.extend(extra_products)

    context = {
        'product': product,
        'related_products': related_products,
    }

    return render(
        request,
        'store/product_detail.html',
        context
    )


def register(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            # Automatically log in the new customer
            auth_login(request, user)

            messages.success(
                request,
                'Your O\'Clock account has been created successfully!'
            )

            return redirect('home')

    else:
        form = CustomerRegistrationForm()

    return render(
        request,
        'store/register.html',
        {'form': form}
    )

@login_required
def profile(request):
    return render(request, 'store/profile.html')

def search_suggestions(request):
    query = request.GET.get('q', '').strip()

    if len(query) < 1:
        return JsonResponse({'results': []})

    products = Product.objects.filter(
        is_active=True
    ).filter(
        Q(name__icontains=query) |
        Q(brand__name__icontains=query) |
        Q(model_number__icontains=query)
    ).select_related(
        'brand'
    ).order_by('name')[:6]

    results = []

    for product in products:
        results.append({
            'id': product.id,
            'name': product.name,
            'brand': product.brand.name,
            'image': product.image.url if product.image else '',
        })

    return JsonResponse({'results': results})




@login_required
def cart(request):
    customer_cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        action = request.POST.get('action')

        cart_item = get_object_or_404(
            CartItem,
            id=item_id,
            cart=customer_cart
        )

        if action == 'increase':
            if cart_item.quantity < cart_item.product.stock:
                cart_item.quantity += 1
                cart_item.save()
                messages.success(request, 'Quantity increased.')
            else:
                messages.error(
                    request,
                    'Sorry, maximum available stock reached.'
                )

        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                messages.success(request, 'Quantity decreased.')
            else:
                messages.info(
                    request,
                    'Quantity cannot be less than 1. Remove the item instead.'
                )

        elif action == 'remove':
            cart_item.delete()
            messages.success(request, 'Item removed from your cart.')

        return redirect('cart')

    cart_items = customer_cart.items.select_related(
        'product',
        'product__brand'
    ).all()

    subtotal = 0

    for item in cart_items:
        item.line_total = item.product.price * item.quantity
        subtotal += item.line_total

    context = {
        'cart': customer_cart,
        'cart_items': cart_items,
        'subtotal': subtotal,
    }

    return render(request, 'store/cart.html', context)





@login_required
def checkout(request):
    customer_cart = get_object_or_404(
        Cart,
        user=request.user
    )

    cart_items = customer_cart.items.select_related(
        'product',
        'product__brand'
    ).all()

    if not cart_items.exists():
        messages.warning(
            request,
            'Your cart is empty. Add products before checkout.'
        )
        return redirect('shop')

    subtotal = sum(
        item.product.price * item.quantity
        for item in cart_items
    )

    for item in cart_items:
        item.line_total = item.product.price * item.quantity

    shipping_fee = 0
    total_amount = subtotal + shipping_fee

    if request.method == 'POST':

        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        shipping_address = request.POST.get(
            'shipping_address', ''
        ).strip()
        payment_method = request.POST.get('payment_method')

        # Validate required fields
        if not all([
            full_name,
            email,
            phone,
            shipping_address
        ]):
            messages.error(
                request,
                'Please fill in all delivery details.'
            )
            return redirect('checkout')

        # Validate email
        try:
            validate_email(email)
        except ValidationError:
            messages.error(
                request,
                'Please enter a valid email address.'
            )
            return redirect('checkout')

        # Validate phone number
        if (
            not re.fullmatch(r'[0-9+\-\s]{7,20}', phone)
            or len(re.sub(r'\D', '', phone)) < 7
        ):
            messages.error(
                request,
                'Please enter a valid phone number.'
            )
            return redirect('checkout')

        if len(shipping_address) < 10:
            messages.error(
                request,
                'Please enter a complete delivery address.'
            )
            return redirect('checkout')

        if payment_method not in ['Khalti', 'COD']:
            messages.error(
                request,
                'Please select a valid payment method.'
            )
            return redirect('checkout')

        # Khalti will be connected in the next stage.
        # Do not create an unpaid order yet.
        if payment_method == 'Khalti':
            messages.info(
                request,
                'Khalti payment integration is coming next. '
                'Your cart has not been changed.'
            )
            return redirect('checkout')

        # Process Cash on Delivery
        with transaction.atomic():

            # Lock the customer's cart to prevent duplicate orders.
            locked_cart = Cart.objects.select_for_update().get(
                user=request.user
            )

            locked_items = list(
                locked_cart.items.select_for_update().all()
            )

            if not locked_items:
                messages.warning(
                    request,
                    'Your cart is empty.'
                )
                return redirect('shop')

            subtotal = 0
            products = []

            # Lock products and validate stock again.
            for item in locked_items:

                product = Product.objects.select_for_update().get(
                    id=item.product_id
                )

                if (
                    not product.is_active
                    or product.stock < item.quantity
                ):
                    messages.error(
                        request,
                        f'{product.name} is unavailable or '
                        'has insufficient stock.'
                    )
                    return redirect('cart')

                subtotal += product.price * item.quantity
                products.append((item, product))

            total_amount = subtotal + shipping_fee

            # Create the order.
            order = Order.objects.create(
                user=request.user,
                full_name=full_name,
                email=email,
                phone=phone,
                shipping_address=shipping_address,
                subtotal=subtotal,
                shipping_fee=shipping_fee,
                total_amount=total_amount
            )

            # Create order items and update stock.
            for item, product in products:

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item.quantity,
                    unit_price=product.price
                )

                product.stock -= item.quantity
                product.save(update_fields=['stock'])

            # Create payment record.
            Payment.objects.create(
                order=order,
                payment_method='COD',
                amount=total_amount,
                status='Pending'
            )

            # Clear customer's cart.
            locked_cart.items.all().delete()

        messages.success(
            request,
            f'Order #{order.id} placed successfully!'
        )

        return redirect('home')

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping_fee': shipping_fee,
        'total_amount': total_amount,
    }

    return render(
        request,
        'store/checkout.html',
        context
    )

@login_required
def add_to_cart(request, product_id):

    if request.method != 'POST':
        return redirect('shop')

    with transaction.atomic():

        product = get_object_or_404(
            Product.objects.select_for_update(),
            id=product_id,
            is_active=True
        )

        if product.stock < 1:
            messages.error(
                request,
                'Sorry, this watch is currently out of stock.'
            )
            return redirect('shop')

        customer_cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        cart_item, item_created = CartItem.objects.get_or_create(
            cart=customer_cart,
            product=product,
            defaults={'quantity': 1}
        )

        if not item_created:
            if cart_item.quantity >= product.stock:
                messages.error(
                    request,
                    'Maximum available stock already reached in your cart.'
                )
                return redirect('shop')

            cart_item.quantity += 1
            cart_item.save(update_fields=['quantity'])

    messages.success(
        request,
        f'{product.name} has been added to your cart!'
    )

    return redirect('shop')


def newsletter_subscribe(request):

    if request.method != 'POST':
        return redirect('home')

    email = request.POST.get('email', '').strip().lower()

    # Validate email
    try:
        validate_email(email)
    except ValidationError:
        messages.error(
            request,
            'Please enter a valid email address.'
        )
        return redirect('home')

    # Check whether the email already exists
    subscriber, created = NewsletterSubscriber.objects.get_or_create(
        email=email
    )

    if not created:

        if subscriber.is_active:
            messages.info(
                request,
                'You are already subscribed to our newsletter.'
            )
            return redirect('home')

        # Reactivate an inactive subscription
        subscriber.is_active = True
        subscriber.unsubscribed_at = None
        subscriber.save(
            update_fields=['is_active', 'unsubscribed_at']
        )

    # Send welcome email
    subject = "Welcome to O'Clock Newsletter!"

    message = (
        "Hello!\n\n"
        "Thank you for subscribing to O'Clock.\n"
        "Stay connected to discover our latest watches, "
        "collections and updates.\n\n"
        "Discover Your Time.\n"
        "O'Clock Team"
    )

    try:
        send_mail(
            subject,
            message,
            None,
            [email],
            fail_silently=False
        )

        messages.success(
            request,
            'Thank you for subscribing! '
            'A welcome email has been sent.'
        )

    except Exception:
        messages.warning(
            request,
            'You are subscribed, but the welcome email '
            'could not be sent.'
        )

    return redirect('home')


def about(request):
    return render(request, 'store/about.html')

def contact(request):

    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        # Validate required fields
        if not all([name, email, subject, message]):
            messages.error(
                request,
                'Please fill in all fields.'
            )
            return redirect('contact')

        # Validate email
        try:
            validate_email(email)
        except ValidationError:
            messages.error(
                request,
                'Please enter a valid email address.'
            )
            return redirect('contact')

        # Send contact message
        try:
            send_mail(
                subject=f"O'Clock Contact: {subject}",
                message=(
                    f"Name: {name}\n"
                    f"Email: {email}\n\n"
                    f"Message:\n{message}"
                ),
                from_email=None,
                recipient_list=[None] if False else [
                    'purnimapant77@gmail.com'
                ],
                fail_silently=False,
                reply_to=[email]
            )

            messages.success(
                request,
                'Thank you for contacting us! '
                'Your message has been submitted successfully.'
            )

        except Exception:
            messages.error(
                request,
                'Sorry, your message could not be sent. '
                'Please try again later.'
            )

        return redirect('contact')

    return render(request, 'store/contact.html')