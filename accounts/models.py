from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'System Administrator'),
        ('helpdesk', 'Helpdesk Staff'),
        ('driver', 'Driver'),
        ('passenger', 'Passenger'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='passenger')
    phone = models.CharField(max_length=20, blank=True, null=True)
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )
    is_available = models.BooleanField(default=True, help_text='For drivers: availability status')
    
    def get_dashboard_url(self):
        if self.role == 'admin':
            return reverse('admin_dashboard')
        elif self.role == 'helpdesk':
            return reverse('helpdesk_dashboard')
        elif self.role == 'driver':
            return reverse('driver_dashboard')
        else:
            return reverse('passenger_dashboard')
    
    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
    
    class Meta:
        ordering = ['-date_joined']


class Notification(models.Model):
    recipient = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    title = models.CharField(max_length=200)
    message = models.TextField(blank=True)
    url = models.CharField(max_length=500, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient}: {self.title}" 
