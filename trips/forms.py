from django import forms
from django.utils import timezone
from .models import TripRequest, DriverAssignment
from accounts.models import User

class TripRequestForm(forms.ModelForm):
    class Meta:
        model = TripRequest
        fields = ['destination', 'purpose', 'pickup_location', 'date_needed', 'estimated_duration', 'num_passengers', 'special_requests', 'priority']
        widgets = {
            'destination': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Where do you need to go?'}),
            'purpose': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Purpose of the trip'}),
            'pickup_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pickup location'}),
            'date_needed': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'estimated_duration': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 2 hours, 1 day'}),
            'num_passengers': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'special_requests': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Any special requirements?'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def clean_date_needed(self):
        date_needed = self.cleaned_data.get('date_needed')
        if date_needed and date_needed < timezone.now():
            raise forms.ValidationError("Trip date must be in the future.")
        return date_needed

class TripStatusUpdateForm(forms.ModelForm):
    class Meta:
        model = TripRequest
        fields = ['status', 'helpdesk_notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'helpdesk_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class DriverAssignmentForm(forms.ModelForm):
    driver = forms.ModelChoiceField(
        queryset=User.objects.filter(role='driver', is_available=True),
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Select Driver"
    )
    vehicle = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Vehicle Plate Number or ID'
    }))
    
    class Meta:
        model = DriverAssignment
        fields = ['driver', 'vehicle']

class DriverProgressForm(forms.ModelForm):
    class Meta:
        model = DriverAssignment
        fields = ['status', 'start_odometer', 'end_odometer', 'fuel_used', 'driver_notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'start_odometer': forms.NumberInput(attrs={'class': 'form-control'}),
            'end_odometer': forms.NumberInput(attrs={'class': 'form-control'}),
            'fuel_used': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'driver_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
