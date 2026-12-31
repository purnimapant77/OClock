
from django.shortcuts import render
from django.db.models import Q
from .models import Product, Brand, Category
from django.core.paginator import Paginator


def home(request):
    products = Product.objects.filter(
        is_active=True
    ).select_related(
        'brand', 'category'
    ).order_by('-created_at')[:8]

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
