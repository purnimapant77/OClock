from django.urls import path
from . import views

from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', views.shop, name='shop'),
    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),
    path('register/', views.register, name='register'),

    path(
        'login/',
        LoginView.as_view(
            template_name='store/login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),

    path(
        'logout/',
        LogoutView.as_view(next_page='home'),
        name='logout'
    ),
    path('profile/', views.profile, name='profile'),
    path(
        'search-suggestions/',
        views.search_suggestions,
        name='search_suggestions'
    ),
    path('cart/', views.cart, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path(
        'add-to-cart/<int:product_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),
    path(
        'newsletter/subscribe/',
        views.newsletter_subscribe,
        name='newsletter_subscribe'
    ),
    path('about/', views.about, name='about'),

    path('contact/', views.contact, name='contact'),
]

