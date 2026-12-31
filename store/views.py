
from django.shortcuts import render
from django.db.models import Q
from .models import Product, Brand, Category
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404



def home(request):
    # All active products (used for other homepage features)
    products = Product.objects.filter(
        is_active=True
    ).select_related(
        'brand', 'category'
    ).order_by('-created_at')[:8]

    # Only active and featured products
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

    # Brand filter
    selected_brands = request.GET.getlist('brand')

    if selected_brands:
        products = products.filter(
            brand__id__in=selected_brands
        )

    # Category filter
    selected_categories = request.GET.getlist('category')

    if selected_categories:
        products = products.filter(
            category__id__in=selected_categories
        )

    # Price filter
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

    # Sorting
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

    related_products = Product.objects.filter(
        is_active=True,
        category=product.category
    ).exclude(
        id=product.id
    ).select_related(
        'brand', 'category'
    )[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }

    return render(
        request,
        'store/product_detail.html',
        context
    )