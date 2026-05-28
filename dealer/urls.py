from django.urls import path
from . import views

urlpatterns = [
    path('', views.portal_entry, name='portal_entry'),
    path('dashboard/', views.dealer_dashboard, name='dealer_dashboard'),
    path('add-medicine/', views.add_medicine, name='add_medicine'),
    path('manage-medicines/', views.manage_medicines, name='manage_medicines'),
    
    # Stock / Inventory Routes
    path('add-stock/', views.add_stock, name='add_stock'),
    path('manage-stock/', views.manage_stock, name='manage_stock'),
    path('edit-stock/<int:stock_id>/', views.edit_stock, name='edit_stock'),
    path('delete-stock/<int:stock_id>/', views.delete_stock, name='delete_stock'),

    # Orders Routes
    path('orders/', views.manage_orders, name='manage_orders'),
    path('orders/<int:order_id>/', views.dealer_order_detail, name='dealer_order_detail'),
    path('orders/<int:order_id>/update/', views.update_order_status, name='update_order_status'),
    path('orders/<int:order_id>/assign/', views.assign_delivery_person, name='assign_delivery_person'),
    path('orders/<int:order_id>/invoice/', views.print_invoice, name='print_invoice'),

    # Customers Routes
    path('customers/', views.manage_customers, name='manage_customers'),

    # Reports
    path('reports/', views.dealer_reports, name='dealer_reports'),

    # Settings
    path('profile/', views.dealer_profile, name='dealer_profile'),
]

