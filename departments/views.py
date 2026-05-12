from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Department
from accounts.models import User
from trips.models import TripRequest
from .forms import DepartmentForm

@login_required
def department_list(request):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    departments = Department.objects.prefetch_related('users').all()
    paginator = Paginator(departments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'departments/department_list.html', {'page_obj': page_obj})

@login_required
def department_create(request):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    form = DepartmentForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'Department created successfully.')
            return redirect('department_list')
    
    return render(request, 'departments/department_form.html', {'form': form, 'title': 'Create Department'})

@login_required
def department_update(request, pk):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    dept = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=dept)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated successfully.')
            return redirect('department_list')
    
    return render(request, 'departments/department_form.html', {'form': form, 'title': 'Update Department', 'object': dept})

@login_required
def department_delete(request, pk):
    if not request.user.role == 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        dept.delete()
        messages.success(request, 'Department deleted successfully.')
        return redirect('department_list')
    
    return render(request, 'departments/department_confirm_delete.html', {'object': dept})

@login_required
def department_detail(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    
    staff = User.objects.filter(department=dept)
    tickets = TripRequest.objects.filter(department=dept).order_by('-created_at')[:20]
    
    context = {
        'department': dept,
        'staff': staff,
        'tickets': tickets,
        'stats': {
            'staff_count': staff.count(),
            'driver_count': staff.filter(role='driver').count(),
            'helpdesk_count': staff.filter(role='helpdesk').count(),
            'passenger_count': staff.filter(role='passenger').count(),
            'ticket_count': TripRequest.objects.filter(department=dept).count(),
        }
    }
    return render(request, 'departments/department_detail.html', context)