from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_approved', 'phone')
    list_filter = ('role', 'is_approved')
    search_fields = ('user__username', 'phone')
    list_editable = ('is_approved',)
