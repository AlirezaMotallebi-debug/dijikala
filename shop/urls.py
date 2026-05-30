from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('stores/', views.stores_list, name='stores'),
    path('stores/<int:store_id>/', views.store_detail, name='store_detail'),
    path('seller/', views.seller_panel, name='seller_panel'),
    path('seller/create-store/', views.create_store, name='create_store'),
    path('seller/add-product/<int:store_id>/', views.add_product, name='add_product'),
    path('customer/', views.customer_panel, name='customer_panel'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment/', views.payment_view, name='payment'),
    path('thank-you/', views.thank_you, name='thank_you'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
]