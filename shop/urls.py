from django.urls import path
from . import views

urlpatterns = [
    path('', views.shop_home, name='shop_home'),
    path('dashboard/', views.shop_dashboard, name='shop_dashboard'),
    path('medicines/', views.medicines_list, name='medicines_list'),
    
    # Cart Routes
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:medicine_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:medicine_id>/', views.cart_remove, name='cart_remove'),
    
    # Checkout & Orders Routes
    path('checkout/', views.checkout, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),

    # Profile Route
    path('profile/', views.shop_profile, name='shop_profile'),
]

