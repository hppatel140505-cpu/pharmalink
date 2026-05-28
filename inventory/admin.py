from django.contrib import admin
from .models import Medicine, Stock

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'manufacturer', 'price', 'total_stock', 'created_at')
    list_filter = ('category', 'manufacturer')
    search_fields = ('name', 'manufacturer', 'description')
    ordering = ('-created_at',)

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('medicine', 'batch_number', 'quantity', 'manufacturing_date', 'expiry_date', 'status', 'created_at')
    list_filter = ('expiry_date', 'medicine')
    search_fields = ('batch_number', 'medicine__name')
    ordering = ('expiry_date',)

