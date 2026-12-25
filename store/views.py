from django.shortcuts import render
from .models import Product, Brand


def home(request):
    products = Product.objects.filter(
        is_active=True
    ).select_related(
        'brand', 'category'
    ).order_by('-created_at')[:8]

    brands = Brand.objects.filter(
        is_active=True
    ).order_by('name')

    context = {
        'products': products,
        'brands': brands,
    }

    return render(request, 'store/home.html', context)