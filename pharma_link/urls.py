from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    # Admin interface
    path('admin/', admin.site.urls),
    
    # Storefront logic (Home, Medicine Listing)
    path('', include('shop.urls')),
    
    # Dealer dashboard logic
    path('dealer/', include('dealer.urls')),
    
    # Authentication (Login/Signup)
    path('accounts/', include('accounts.urls')),
    
    # Delivery Module
    path('delivery/', include('delivery.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
