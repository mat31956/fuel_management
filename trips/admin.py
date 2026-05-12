from django.contrib import admin
from .models import TripRequest, DriverAssignment

@admin.register(TripRequest)
class TripRequestAdmin(admin.ModelAdmin):
    list_display = ['ticket_number', 'passenger', 'department', 'destination', 'status', 'priority', 'assigned_driver', 'date_needed', 'created_at']
    list_filter = ['status', 'priority', 'department', 'created_at']
    search_fields = ['ticket_number', 'destination', 'purpose', 'passenger__username', 'passenger__first_name', 'passenger__last_name']
    list_editable = ['status', 'priority']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Request Info', {
            'fields': ('ticket_number', 'passenger', 'department', 'destination', 'purpose', 'pickup_location')
        }),
        ('Scheduling', {
            'fields': ('date_needed', 'estimated_duration', 'num_passengers')
        }),
        ('Status & Assignment', {
            'fields': ('status', 'priority', 'assigned_driver', 'assigned_by', 'assigned_at')
        }),
        ('Notes', {
            'fields': ('special_requests', 'helpdesk_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'completed_at')
        }),
    )
    readonly_fields = ['ticket_number', 'created_at', 'updated_at', 'assigned_at', 'completed_at']

@admin.register(DriverAssignment)
class DriverAssignmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'trip_request', 'driver', 'vehicle', 'status', 'fuel_used', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['trip_request__ticket_number', 'driver__username', 'vehicle']
    list_editable = ['status']