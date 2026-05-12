from django.db import models
from django.urls import reverse
from django.conf import settings

class TripRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('rejected', 'Rejected'),
    )
    
    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    )
    
    ticket_number = models.CharField(max_length=20, unique=True, editable=False)
    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='trip_requests',
        limit_choices_to={'role': 'passenger'}
    )
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.CASCADE,
        related_name='trip_requests'
    )
    
    # Trip details
    destination = models.CharField(max_length=255)
    purpose = models.TextField()
    pickup_location = models.CharField(max_length=255, default='Main Office')
    date_needed = models.DateTimeField()
    estimated_duration = models.CharField(max_length=50, blank=True, null=True, help_text='e.g., 2 hours, 1 day')
    num_passengers = models.PositiveIntegerField(default=1)
    special_requests = models.TextField(blank=True, null=True)
    
    # Status and priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal')
    
    # Assignment
    assigned_driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_trips',
        limit_choices_to={'role': 'driver'}
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='trips_assigned'
    )
    assigned_at = models.DateTimeField(null=True, blank=True)
    
    # Helpdesk notes
    helpdesk_notes = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Trip Request'
        verbose_name_plural = 'Trip Requests'

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            import datetime
            today = datetime.date.today()
            count = TripRequest.objects.filter(created_at__date=today).count() + 1
            self.ticket_number = f"TKT-{today.strftime('%Y%m%d')}-{count:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_number} - {self.destination} ({self.status})"

    def get_absolute_url(self):
        return reverse('trip_detail', kwargs={'pk': self.pk})


class DriverAssignment(models.Model):
    STATUS_CHOICES = (
        ('assigned', 'Assigned'),
        ('accepted', 'Accepted'),
        ('en_route', 'En Route'),
        ('at_pickup', 'At Pickup'),
        ('in_transit', 'In Transit'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    trip_request = models.OneToOneField(
        TripRequest,
        on_delete=models.CASCADE,
        related_name='assignment'
    )
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='driver_assignments',
        limit_choices_to={'role': 'driver'}
    )
    vehicle = models.CharField(max_length=100, blank=True, null=True, help_text='Vehicle plate number or ID')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='assigned')
    
    # Odometer readings
    start_odometer = models.PositiveIntegerField(null=True, blank=True)
    end_odometer = models.PositiveIntegerField(null=True, blank=True)
    fuel_used = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text='Fuel used in liters/gallons')
    
    # Trip tracking
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Driver notes
    driver_notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Assignment #{self.id} - {self.driver.get_full_name()} for {self.trip_request.ticket_number}"

    @property
    def distance_traveled(self):
        if self.start_odometer and self.end_odometer:
            return self.end_odometer - self.start_odometer
        return None