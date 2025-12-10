"""
Custom Decorators for Role-Based Access Control
"""

from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def super_admin_required(view_func):
    """Decorator to require Super Admin role"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        try:
            admin_profile = request.user.admin_profile
            if admin_profile.role == 'super_admin':
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'Access denied. Super Admin privileges required.')
                return redirect('dashboard')
        except:
            messages.error(request, 'Access denied. Admin profile not found.')
            return redirect('dashboard')
    
    return wrapper


def inventory_admin_required(view_func):
    """Decorator to require Inventory Admin or Super Admin role"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        try:
            admin_profile = request.user.admin_profile
            if admin_profile.role in ['super_admin', 'inventory_admin']:
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'Access denied. Inventory Admin privileges required.')
                return redirect('dashboard')
        except:
            messages.error(request, 'Access denied. Admin profile not found.')
            return redirect('dashboard')
    
    return wrapper


def department_admin_required(view_func):
    """Decorator to require Department Admin or Super Admin role"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        try:
            admin_profile = request.user.admin_profile
            if admin_profile.role in ['super_admin', 'department_admin']:
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'Access denied. Department Admin privileges required.')
                return redirect('dashboard')
        except:
            messages.error(request, 'Access denied. Admin profile not found.')
            return redirect('dashboard')
    
    return wrapper


def employee_login_required(view_func):
    """Decorator to require employee session"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        employee_id = request.session.get('employee_id')
        if not employee_id:
            messages.error(request, 'Please log in to access this page.')
            return redirect('employee_login')
        
        from .models import Employee
        try:
            employee = Employee.objects.get(id=employee_id, is_active=True)
            request.employee = employee
            return view_func(request, *args, **kwargs)
        except Employee.DoesNotExist:
            messages.error(request, 'Invalid employee session.')
            return redirect('employee_login')
    
    return wrapper