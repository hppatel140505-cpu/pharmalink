from django.urls import path
from . import views

urlpatterns = [
    # ── Dealer Auth ──
    path('dealer/signup/', views.dealer_signup, name='dealer_signup'),
    path('dealer/login/', views.dealer_login, name='dealer_login'),
    path('dealer/logout/', views.dealer_logout, name='dealer_logout'),

    # ── Shop / Customer Auth ──
    path('shop/signup/', views.shop_signup, name='shop_signup'),
    path('shop/login/', views.shop_login, name='shop_login'),
    path('shop/logout/', views.shop_logout, name='shop_logout'),
]
