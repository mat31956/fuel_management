from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'get_full_name', 'role', 'department', 'phone', 'is_available', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_available', 'department', 'date_joined']
    search_fields = ['username', 'first_name', 'last_name', 'email', 'phone']
    list_editable = ['is_active', 'is_available']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'department', 'phone', 'is_available')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {
            'classes': ('wide',),
            'fields': ('role', 'department', 'phone', 'is_available'),
        }),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username
    get_full_name.short_description = 'Name'
