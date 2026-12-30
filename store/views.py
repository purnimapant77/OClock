
from django.shortcuts import render
from django.db.models import Q
from .models import Product, Brand, Category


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
    ).order_by('name')

    brands = Brand.objects.filter(
        is_active=True
    ).order_by('name')

    categories = Category.objects.filter(
        is_active=True
    ).order_by('name')

    context = {
        'products': products,
        'brands': brands,
        'categories': categories,
    }

    return render(request, 'store/shop.html', context)
