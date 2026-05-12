from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from .forms import PassengerRegistrationForm, UserLoginForm, UserCreateForm, UserUpdateForm, PasswordChangeCustomForm
from .models import User, Notification
from departments.models import Department
from trips.models import TripRequest, DriverAssignment

def login_view(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())
    
    form = UserLoginForm(data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect(user.get_dashboard_url())
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

def register_view(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())
    
    form = PassengerRegistrationForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'passenger'
            user.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to the system.')
            return redirect('passenger_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def admin_dashboard(request):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied. Administrator only.')
        return redirect(request.user.get_dashboard_url())
    
    departments = Department.objects.annotate(
        user_count=Count('users'),
        ticket_count=Count('trip_requests')
    )
    
    stats = {
        'total_users': User.objects.count(),
        'total_departments': Department.objects.count(),
        'total_tickets': TripRequest.objects.count(),
        'pending_tickets': TripRequest.objects.filter(status='pending').count(),
        'approved_tickets': TripRequest.objects.filter(status='approved').count(),
        'completed_trips': TripRequest.objects.filter(status='completed').count(),
        'total_drivers': User.objects.filter(role='driver').count(),
        'available_drivers': User.objects.filter(role='driver', is_available=True).count(),
    }
    
    recent_tickets = TripRequest.objects.select_related('passenger', 'department').order_by('-created_at')[:10]
    
    context = {
        'departments': departments,
        'stats': stats,
        'recent_tickets': recent_tickets,
    }
    return render(request, 'accounts/admin_dashboard.html', context)

@login_required
def helpdesk_dashboard(request):
    if request.user.role not in ['admin', 'helpdesk']:
        messages.error(request, 'Access denied.')
        return redirect(request.user.get_dashboard_url())
    
    dept = request.user.department
    
    if request.user.role == 'admin':
        tickets = TripRequest.objects.select_related('passenger', 'department', 'assigned_driver').all()
    else:
        tickets = TripRequest.objects.select_related('passenger', 'assigned_driver').filter(department=dept)
    
    stats = {
        'total_tickets': tickets.count(),
        'pending': tickets.filter(status='pending').count(),
        'approved': tickets.filter(status='approved').count(),
        'in_progress': tickets.filter(status='in_progress').count(),
        'completed': tickets.filter(status='completed').count(),
        'cancelled': tickets.filter(status='cancelled').count(),
    }
    
    available_drivers = User.objects.filter(role='driver', is_available=True)
    if dept:
        available_drivers = available_drivers.filter(department=dept)
    
    context = {
        'tickets': tickets.order_by('-created_at')[:50],
        'stats': stats,
        'available_drivers': available_drivers,
        'department': dept,
    }
    return render(request, 'accounts/helpdesk_dashboard.html', context)

@login_required
def driver_dashboard(request):
    if request.user.role not in ['admin', 'driver']:
        messages.error(request, 'Access denied.')
        return redirect(request.user.get_dashboard_url())
    
    if request.user.role == 'admin':
        assignments = DriverAssignment.objects.select_related('trip_request', 'driver').all()
    else:
        assignments = DriverAssignment.objects.select_related('trip_request').filter(driver=request.user)
    
    today = timezone.localdate()

    open_assignments = assignments.exclude(status__in=['completed', 'cancelled'])
    active_trips = open_assignments.filter(trip_request__date_needed__date=today)
    upcoming_trips = open_assignments.filter(trip_request__date_needed__date__gt=today)
    completed_trips = assignments.filter(status='completed')
    
    context = {
        'active_trips': active_trips,
        'upcoming_trips': upcoming_trips,
        'completed_trips': completed_trips,
        'assignments': assignments.order_by('-created_at'),
    }
    return render(request, 'accounts/driver_dashboard.html', context)

@login_required
def passenger_dashboard(request):
    if request.user.role not in ['admin', 'passenger']:
        messages.error(request, 'Access denied.')
        return redirect(request.user.get_dashboard_url())
    
    if request.user.role == 'admin':
        tickets = TripRequest.objects.select_related('passenger', 'department').all()
    else:
        tickets = TripRequest.objects.select_related('department').filter(passenger=request.user)
    
    context = {
        'tickets': tickets.order_by('-created_at'),
        'ticket_stats': {
            'total': tickets.count(),
            'pending': tickets.filter(status='pending').count(),
            'approved': tickets.filter(status='approved').count(),
            'in_progress': tickets.filter(status='in_progress').count(),
            'completed': tickets.filter(status='completed').count(),
        }
    }
    return render(request, 'accounts/passenger_dashboard.html', context)

@login_required
def user_list(request):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    users = User.objects.select_related('department').all()
    
    role_filter = request.GET.get('role')
    dept_filter = request.GET.get('department')
    search = request.GET.get('search')
    
    if role_filter:
        users = users.filter(role=role_filter)
    if dept_filter:
        users = users.filter(department_id=dept_filter)
    if search:
        users = users.filter(Q(username__icontains=search) | Q(first_name__icontains=search) | Q(last_name__icontains=search) | Q(email__icontains=search))
    
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'departments': Department.objects.all(),
        'role_choices': User.ROLE_CHOICES,
        'role_filter': role_filter,
        'dept_filter': dept_filter,
        'search': search,
    }
    return render(request, 'accounts/user_list.html', context)

@login_required
def user_create(request):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    form = UserCreateForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'User created successfully.')
            return redirect('user_list')
    
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Create User'})

@login_required
def user_update(request, pk):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    user = get_object_or_404(User, pk=pk)
    form = UserUpdateForm(request.POST or None, instance=user)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'User updated successfully.')
            return redirect('user_list')
    
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Update User', 'object': user})

@login_required
def user_delete(request, pk):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        if user == request.user:
            messages.error(request, 'You cannot delete yourself.')
        else:
            user.delete()
            messages.success(request, 'User deleted successfully.')
        return redirect('user_list')
    
    return render(request, 'accounts/user_confirm_delete.html', {'object': user})


@login_required
def settings_view(request):
    form = PasswordChangeCustomForm(user=request.user, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been updated.')
            return redirect('account_settings')
        messages.error(request, 'Please correct the errors below.')

    return render(request, 'accounts/settings.html', {'form': form})


@login_required
def notification_open(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=['is_read'])
    return redirect(notification.url or request.user.get_dashboard_url())


@login_required
def notifications_mark_all_read(request):
    if request.method == 'POST':
        Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        messages.success(request, 'Notifications marked as read.')
    return redirect(request.META.get('HTTP_REFERER') or request.user.get_dashboard_url())


@login_required
def notifications_poll(request):
    try:
        limit = int(request.GET.get('limit', 10))
    except (TypeError, ValueError):
        limit = 10
    limit = max(1, min(limit, 30))

    unread_count = Notification.objects.filter(recipient=request.user, is_read=False).count()
    latest = (
        Notification.objects.filter(recipient=request.user)
        .only('id', 'title', 'message', 'url', 'is_read', 'created_at')
        .order_by('-created_at')[:limit]
    )

    items = []
    for n in latest:
        created_at = timezone.localtime(n.created_at)
        items.append(
            {
                'id': n.pk,
                'title': n.title,
                'message': n.message,
                'is_read': n.is_read,
                'created_at': created_at.isoformat(),
                'created_at_display': date_format(created_at, 'M d, H:i'),
                'url': n.url,
                'open_url': reverse('notification_open', args=[n.pk]),
            }
        )

    return JsonResponse({'unread_count': unread_count, 'items': items})
