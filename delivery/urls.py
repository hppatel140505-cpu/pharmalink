from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.delivery_login, name='delivery_login'),
    path('signup/', views.delivery_signup, name='delivery_signup'),
    path('logout/', views.delivery_logout, name='delivery_logout'),
    path('dashboard/', views.delivery_dashboard, name='delivery_dashboard'),
    path('orders/<int:order_id>/', views.delivery_order_detail, name='delivery_order_detail'),
    path('orders/<int:order_id>/update/', views.update_delivery_status, name='update_delivery_status'),
]
