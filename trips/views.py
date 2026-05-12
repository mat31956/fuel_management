from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest
from .models import TripRequest, DriverAssignment
from .forms import TripRequestForm, TripStatusUpdateForm, DriverAssignmentForm, DriverProgressForm
from accounts.models import User, Notification
from departments.models import Department


def _bulk_notify(*, recipients, title: str, message: str = '', url: str = ''):
    recipients = [u for u in recipients if u and getattr(u, 'is_active', True)]
    if not recipients:
        return

    recipients = list({u.pk: u for u in recipients}.values())
    Notification.objects.bulk_create(
        [
            Notification(recipient=user, title=title, message=message, url=url)
            for user in recipients
        ]
    )

@login_required
def trip_list(request):
    user = request.user
    
    if user.role == 'admin':
        trips = TripRequest.objects.select_related('passenger', 'department', 'assigned_driver').all()
    elif user.role == 'helpdesk':
        trips = TripRequest.objects.select_related('passenger', 'assigned_driver').filter(department=user.department)
    elif user.role == 'driver':
        trips = TripRequest.objects.select_related('passenger', 'department').filter(assigned_driver=user)
    else:
        trips = TripRequest.objects.select_related('department').filter(passenger=user)
    
    # Filters
    status = request.GET.get('status')
    priority = request.GET.get('priority')
    search = request.GET.get('search')
    
    if status:
        trips = trips.filter(status=status)
    if priority:
        trips = trips.filter(priority=priority)
    if search:
        trips = trips.filter(Q(destination__icontains=search) | Q(ticket_number__icontains=search) | Q(purpose__icontains=search))
    
    paginator = Paginator(trips.order_by('-created_at'), 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status_choices': TripRequest.STATUS_CHOICES,
        'priority_choices': TripRequest.PRIORITY_CHOICES,
        'status_filter': status,
        'priority_filter': priority,
        'search': search,
    }
    return render(request, 'trips/trip_list.html', context)


@login_required
def trip_print(request):
    user = request.user
    if user.role not in ['admin', 'helpdesk']:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    raw_ids = (request.GET.get('ids') or '').strip()
    if not raw_ids:
        return HttpResponseBadRequest('Missing ids')

    trip_ids = []
    for part in raw_ids.split(','):
        part = part.strip()
        if part.isdigit():
            trip_ids.append(int(part))

    trip_ids = list(dict.fromkeys(trip_ids))
    if not trip_ids:
        return HttpResponseBadRequest('Invalid ids')

    trips = TripRequest.objects.select_related(
        'passenger',
        'department',
        'assigned_driver',
        'assigned_by',
        'assignment',
        'assignment__driver',
    ).filter(pk__in=trip_ids)

    if user.role == 'helpdesk':
        trips = trips.filter(department=user.department)

    trips = trips.order_by('date_needed', 'ticket_number')
    autoprint = request.GET.get('autoprint') in ['1', 'true', 'yes']

    context = {
        'trips': trips,
        'generated_at': timezone.now(),
        'generated_by': user,
        'autoprint': autoprint,
    }
    return render(request, 'trips/trip_print.html', context)

@login_required
def trip_create(request):
    if request.user.role not in ['admin', 'passenger']:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = TripRequestForm(request.POST)
        if form.is_valid():
            trip = form.save(commit=False)
            trip.passenger = request.user
            # Avoid accessing trip.department before department_id is set.
            # If the passenger doesn't have a department on their profile, block submission.
            if not request.user.department_id:
                form.add_error(None, 'Your account has no department. Please contact an administrator to assign your department before submitting a trip request.')
                return render(request, 'trips/trip_form.html', {'form': form, 'title': 'New Trip Request'})

            trip.department_id = request.user.department_id
            trip.save()

            trip_url = trip.get_absolute_url()
            helpdesk_users = User.objects.filter(
                role='helpdesk',
                is_active=True,
                department_id=trip.department_id,
            )
            admin_users = User.objects.filter(role='admin', is_active=True)
            recipients = list(helpdesk_users) + list(admin_users)
            _bulk_notify(
                recipients=recipients,
                title='New Trip Request',
                message=f"{trip.ticket_number} to {trip.destination}",
                url=trip_url,
            )

            messages.success(request, f'Trip request submitted successfully! Ticket: {trip.ticket_number}')
            return redirect('trip_detail', pk=trip.pk)
    else:
        form = TripRequestForm()
    
    return render(request, 'trips/trip_form.html', {'form': form, 'title': 'New Trip Request'})

@login_required
def trip_detail(request, pk):
    trip = get_object_or_404(TripRequest.objects.select_related('passenger', 'department', 'assigned_driver'), pk=pk)
    
    # Authorization check
    user = request.user
    if user.role == 'passenger' and trip.passenger != user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    if user.role == 'helpdesk' and trip.department != user.department:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    if user.role == 'driver' and trip.assigned_driver != user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    assignment = None
    assignment_form = None
    progress_form = None
    
    if hasattr(trip, 'assignment'):
        assignment = trip.assignment
        if user.role in ['driver', 'admin'] and trip.assigned_driver == user or user.role == 'admin':
            progress_form = DriverProgressForm(instance=assignment)
    
    if user.role in ['admin', 'helpdesk'] and trip.status == 'pending':
        available_drivers = User.objects.filter(role='driver', is_available=True)
        if user.department:
            available_drivers = available_drivers.filter(department=user.department)
        assignment_form = DriverAssignmentForm()
        assignment_form.fields['driver'].queryset = available_drivers
    
    context = {
        'trip': trip,
        'assignment': assignment,
        'assignment_form': assignment_form,
        'progress_form': progress_form,
    }
    return render(request, 'trips/trip_detail.html', context)

@login_required
def assign_driver(request, pk):
    trip = get_object_or_404(TripRequest, pk=pk)
    
    if request.user.role not in ['admin', 'helpdesk']:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    if trip.status not in ['pending', 'approved']:
        messages.error(request, 'This trip cannot be assigned.')
        return redirect('trip_detail', pk=pk)
    
    if request.method == 'POST':
        form = DriverAssignmentForm(request.POST)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.trip_request = trip
            assignment.save()
            
            trip.assigned_driver = assignment.driver
            trip.assigned_by = request.user
            trip.assigned_at = timezone.now()
            trip.status = 'approved'
            trip.save()
            
            assignment.driver.is_available = False
            assignment.driver.save()

            trip_url = trip.get_absolute_url()
            _bulk_notify(
                recipients=[assignment.driver, trip.passenger] + list(User.objects.filter(role='admin', is_active=True)),
                title='Trip Assigned',
                message=f"{trip.ticket_number} to {trip.destination}",
                url=trip_url,
            )
            
            messages.success(request, f'Driver {assignment.driver.get_full_name()} assigned successfully.')
            return redirect('trip_detail', pk=pk)
        else:
            messages.error(request, 'Please correct the errors.')
    
    return redirect('trip_detail', pk=pk)

@login_required
def update_trip_status(request, pk):
    trip = get_object_or_404(TripRequest, pk=pk)
    
    if request.user.role not in ['admin', 'helpdesk']:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = TripStatusUpdateForm(request.POST, instance=trip)
        if form.is_valid():
            old_status = trip.status
            trip = form.save()
            
            if old_status != trip.status:
                if trip.status == 'completed' and trip.assigned_driver:
                    trip.assigned_driver.is_available = True
                    trip.assigned_driver.save()
                    trip.completed_at = timezone.now()
                    trip.save()
                    if hasattr(trip, 'assignment'):
                        trip.assignment.completed_at = timezone.now()
                        trip.assignment.save()
                
                if trip.status == 'cancelled' and trip.assigned_driver:
                    trip.assigned_driver.is_available = True
                    trip.assigned_driver.save()

                trip_url = trip.get_absolute_url()
                recipients = [trip.passenger]
                if trip.assigned_driver:
                    recipients.append(trip.assigned_driver)
                _bulk_notify(
                    recipients=recipients,
                    title='Trip Status Updated',
                    message=f"{trip.ticket_number} is now {trip.get_status_display()}",
                    url=trip_url,
                )
            
            messages.success(request, f'Trip status updated to {trip.get_status_display()}.')
            return redirect('trip_detail', pk=pk)
    
    return redirect('trip_detail', pk=pk)

@login_required
def update_driver_progress(request, pk):
    trip = get_object_or_404(TripRequest, pk=pk)
    
    if request.user.role not in ['admin', 'driver']:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    if trip.assigned_driver != request.user and request.user.role != 'admin':
        messages.error(request, 'You are not assigned to this trip.')
        return redirect('dashboard')
    
    if not hasattr(trip, 'assignment'):
        messages.error(request, 'No assignment found for this trip.')
        return redirect('trip_detail', pk=pk)
    
    assignment = trip.assignment
    
    if request.method == 'POST':
        form = DriverProgressForm(request.POST, instance=assignment)
        if form.is_valid():
            old_trip_status = trip.status
            old_assignment_status = assignment.status
            assignment = form.save()
            
            # Update trip status based on assignment status
            if assignment.status == 'en_route':
                trip.status = 'in_progress'
            elif assignment.status == 'completed':
                trip.status = 'completed'
                now = timezone.now()
                trip.completed_at = now
                if not assignment.completed_at:
                    assignment.completed_at = now
                assignment.driver.is_available = True
                assignment.driver.save()
            
            trip.save()
            assignment.save()

            if old_trip_status != 'completed' and trip.status == 'completed':
                trip_url = trip.get_absolute_url()
                helpdesk_users = User.objects.filter(
                    role='helpdesk',
                    is_active=True,
                    department_id=trip.department_id,
                )
                admin_users = User.objects.filter(role='admin', is_active=True)
                _bulk_notify(
                    recipients=list(helpdesk_users) + list(admin_users),
                    title='Trip Completed',
                    message=f"{trip.ticket_number} was completed by the driver",
                    url=trip_url,
                )
            
            messages.success(request, 'Progress updated successfully.')
            return redirect('trip_detail', pk=pk)
        else:
            messages.error(request, 'Please correct the errors.')
    
    return redirect('trip_detail', pk=pk)

@login_required
def trip_delete(request, pk):
    trip = get_object_or_404(TripRequest, pk=pk)
    
    if request.user.role != 'admin' and trip.passenger != request.user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        if trip.assigned_driver:
            trip.assigned_driver.is_available = True
            trip.assigned_driver.save()
        trip.delete()
        messages.success(request, 'Trip request deleted.')
        return redirect('trip_list')
    
    return render(request, 'trips/trip_confirm_delete.html', {'object': trip})
