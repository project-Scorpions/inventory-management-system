"""
Complete Views for Inventory Management System
FINAL VERSION - With Super Admin Notifications and Permanent Messages
Project: LiongTrack - Scorpions Team
Date: 2025-11-22 17:07:58 UTC
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.db.models import Q, Sum, Count, F
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
from django.http import JsonResponse

from .models import (
    Admin, Employee, Product, StockIn, StockOut,
    InventoryBalance, Request, ProcurementPlanning, Conversion,
    Supplier, PurchaseOrder, PurchaseOrderItem, MachineRequest,
    EmployeeTask, ActivityLog, Notification
)
from .forms import (
    LoginForm, EmployeeLoginForm, ProductForm, StockInForm, StockOutForm,
    EmployeeForm, RequestForm, ConversionForm, SupplierForm, 
    PurchaseOrderForm, PurchaseOrderItemFormSet, InventoryBalanceForm,
    MachineRequestForm, MachineRequestApprovalForm, EmployeeTaskForm, TaskUpdateForm
)
from .decorators import (
    super_admin_required, inventory_admin_required, 
    department_admin_required, employee_login_required
)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_or_create_admin_profile(user):
    """Get admin profile for user, create one if it doesn't exist"""
    try:
        return user.admin_profile
    except Admin.DoesNotExist:
        admin_profile = Admin.objects.create(
            user=user,
            name=user.get_full_name() or user.username,
            email=user.email or f"{user.username}@liongtrack.com",
            role='super_admin',
            department='General'
        )
        return admin_profile


def log_activity(user, action, description, module):
    """Helper function to log activities"""
    ActivityLog.objects.create(
        user=user,
        action=action,
        description=description,
        module=module
    )


def notify_super_admin(sender, notification_type, title, message, link=None):
    """Create notification for all Super Admins"""
    super_admins = Admin.objects.filter(role='super_admin')
    for admin in super_admins:
        Notification.objects.create(
            recipient=admin,
            sender=sender,
            notification_type=notification_type,
            title=title,
            message=message,
            link=link
        )


# ==========================================
# AUTHENTICATION VIEWS
# ==========================================

def login_view(request):
    """Admin login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                log_activity(user, 'login', f'Admin logged in', 'auth')
                messages.success(request, f'Welcome back, {user.username}!', extra_tags='permanent')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.', extra_tags='permanent')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


def employee_login_view(request):
    """Simple employee login view (4-digit Staff ID only)"""
    if request.session.get('employee_id'):
        return redirect('employee_dashboard')
    
    if request.method == 'POST':
        form = EmployeeLoginForm(request.POST)
        if form.is_valid():
            staff_id = form.cleaned_data['staff_id']
            
            try:
                employee = Employee.objects.get(staff_id=staff_id, is_active=True)
                request.session['employee_id'] = employee.id
                request.session['employee_name'] = employee.employee_name
                
                messages.success(request, f'Welcome, {employee.employee_name}!', extra_tags='permanent')
                return redirect('employee_dashboard')
            except Employee.DoesNotExist:
                messages.error(request, 'Invalid Staff ID. Please try again.', extra_tags='permanent')
    else:
        form = EmployeeLoginForm()
    
    return render(request, 'accounts/employee_login.html', {'form': form})


@login_required
def logout_view(request):
    """Admin logout view"""
    user = request.user
    logout(request)
    log_activity(user, 'logout', 'Admin logged out', 'auth')
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


def employee_logout_view(request):
    """Employee logout view"""
    employee_name = request.session.get('employee_name', 'Employee')
    request.session.flush()
    messages.success(request, f'Goodbye, {employee_name}!')
    return redirect('employee_login')


# ==========================================
# NOTIFICATION VIEWS (NEW)
# ==========================================

@login_required
def notification_list(request):
    """View all notifications for current user with search, filtering, and pagination"""
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    
    admin_profile = get_or_create_admin_profile(request.user)
    
    # Start with all notifications for this user
    notifications = Notification.objects.filter(
        recipient=admin_profile
    ).select_related('sender').order_by('-created_at')
    
    # Get search and filter parameters
    search_query = request.GET.get('search', '')
    type_filter = request.GET.get('type', 'all')
    status_filter = request.GET.get('status', 'all')
    
    # Apply search filter (search in title and related request number)
    if search_query:
        notifications = notifications.filter(
            Q(title__icontains=search_query) |
            Q(message__icontains=search_query)
        )
    
    # Apply notification type filter
    if type_filter != 'all':
        notifications = notifications.filter(notification_type=type_filter)
    
    # Apply read/unread status filter
    if status_filter == 'unread':
        notifications = notifications.filter(is_read=False)
    elif status_filter == 'read':
        notifications = notifications.filter(is_read=True)
    
    # Calculate statistics (before pagination, but after filtering for accuracy)
    total_count = notifications.count()
    unread_count = notifications.filter(is_read=False).count()
    read_count = notifications.filter(is_read=True).count()
    
    # Pagination - 20 items per page
    paginator = Paginator(notifications, 20)
    page = request.GET.get('page', 1)
    
    try:
        notifications_page = paginator.page(page)
    except PageNotAnInteger:
        notifications_page = paginator.page(1)
    except EmptyPage:
        notifications_page = paginator.page(paginator.num_pages)
    
    context = {
        'notifications': notifications_page,
        'unread_count': unread_count,
        'read_count': read_count,
        'total_count': total_count,
        'search_query': search_query,
        'type_filter': type_filter,
        'status_filter': status_filter,
    }
    
    return render(request, 'inventory/notification_list.html', context)


@login_required
def notification_mark_read(request, pk):
    """Mark single notification as read"""
    admin_profile = get_or_create_admin_profile(request.user)
    notification = get_object_or_404(Notification, pk=pk, recipient=admin_profile)
    notification.mark_as_read()
    
    if notification.link:
        return redirect(notification.link)
    return redirect('notification_list')


@login_required
def notification_mark_all_read(request):
    """Mark all notifications as read"""
    admin_profile = get_or_create_admin_profile(request.user)
    Notification.objects.filter(recipient=admin_profile, is_read=False).update(
        is_read=True,
        read_at=timezone.now()
    )
    messages.success(request, 'All notifications marked as read.', extra_tags='permanent')
    return redirect('notification_list')


@login_required
def get_unread_count(request):
    """API endpoint to get unread notification count"""
    admin_profile = get_or_create_admin_profile(request.user)
    count = Notification.objects.filter(recipient=admin_profile, is_read=False).count()
    return JsonResponse({'count': count})


# ==========================================
# DASHBOARD VIEWS
# ==========================================

@login_required
def dashboard(request):
    """Main admin dashboard with statistics and overview"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    total_products = Product.objects.count()
    total_employees = Employee.objects.filter(is_active=True).count()
    pending_requests = Request.objects.filter(status='Pending').count()
    low_stock_items = InventoryBalance.objects.filter(
        quantity_unit__lt=F('min_stock')
    ).count()
    
    total_suppliers = Supplier.objects.filter(is_active=True).count()
    pending_po = PurchaseOrder.objects.filter(
        status__in=['Draft', 'Submitted', 'Approved']
    ).count()
    
    pending_machine_requests = MachineRequest.objects.filter(status='pending').count()
    
    # Get unread notifications for Super Admin
    unread_notifications = []
    unread_count = 0
    if admin_profile.role == 'super_admin':
        unread_notifications = Notification.objects.filter(
            recipient=admin_profile,
            is_read=False
        ).select_related('sender').order_by('-created_at')[:5]
        unread_count = Notification.objects.filter(recipient=admin_profile, is_read=False).count()
    
    # Role-based data filtering
    if admin_profile.role == 'inventory_admin':
        recent_stock_ins = StockIn.objects.select_related('product', 'admin').order_by('-created_at')[:5]
        recent_stock_outs = StockOut.objects.select_related('product', 'admin').order_by('-created_at')[:5]
        recent_requests = Request.objects.filter(
            status__in=['Pending', 'Approved_Dep']
        ).select_related('employee', 'product').order_by('-date_requested')[:5]
    elif admin_profile.role == 'department_admin':
        recent_stock_ins = []
        recent_stock_outs = []
        recent_requests = Request.objects.filter(admin_dep=admin_profile).select_related('employee', 'product').order_by('-date_requested')[:5]
    else:
        recent_stock_ins = StockIn.objects.select_related('product', 'admin').order_by('-created_at')[:5]
        recent_stock_outs = StockOut.objects.select_related('product', 'admin').order_by('-created_at')[:5]
        recent_requests = Request.objects.select_related('employee', 'product').order_by('-date_requested')[:5]
    
    low_stock_products = InventoryBalance.objects.filter(
        quantity_unit__lt=F('min_stock')
    ).select_related('product')[:10]
    
    out_of_stock = InventoryBalance.objects.filter(quantity_unit__lte=0).count()
    
    context = {
        'admin_profile': admin_profile,
        'total_products': total_products,
        'total_employees': total_employees,
        'pending_requests': pending_requests,
        'low_stock_items': low_stock_items,
        'total_suppliers': total_suppliers,
        'pending_po': pending_po,
        'out_of_stock': out_of_stock,
        'pending_machine_requests': pending_machine_requests,
        'recent_stock_ins': recent_stock_ins,
        'recent_stock_outs': recent_stock_outs,
        'recent_requests': recent_requests,
        'low_stock_products': low_stock_products,
        'unread_notifications': unread_notifications,
        'unread_count': unread_count,
    }
    
    return render(request, 'inventory/dashboard.html', context)


@employee_login_required
def employee_dashboard(request):
    """Employee dashboard - simple view for workers"""
    # request.employee is automatically attached by decorator
    employee = request.employee
    
    pending_tasks = EmployeeTask.objects.filter(
        assigned_to=employee, 
        status__in=['pending', 'in_progress']
    ).order_by('-created_at')
    
    completed_tasks = EmployeeTask.objects.filter(
        assigned_to=employee, 
        status='completed'
    ).order_by('-completed_at')[:10]
    
    total_tasks = EmployeeTask.objects.filter(assigned_to=employee).count()
    completed_count = EmployeeTask.objects.filter(assigned_to=employee, status='completed').count()
    
    context = {
        'employee': employee,
        'pending_tasks': pending_tasks,
        'completed_tasks': completed_tasks,
        'total_tasks': total_tasks,
        'completed_count': completed_count,
    }
    
    return render(request, 'employee/dashboard.html', context)


@employee_login_required
def employee_task_detail_employee(request, pk):
    """Employee view task details"""
    # request.employee is automatically attached by decorator
    task = get_object_or_404(EmployeeTask, pk=pk, assigned_to=request.employee)
    
    return render(request, 'employee/task_detail.html', {'task': task, 'employee': request.employee})


@employee_login_required
def employee_task_update(request, pk):
    """Employee update their task"""
    # request.employee is automatically attached by decorator
    task = get_object_or_404(EmployeeTask, pk=pk, assigned_to=request.employee)
    
    if request.method == 'POST':
        form = TaskUpdateForm(request.POST, instance=task)
        if form.is_valid():
            task = form.save(commit=False)
            
            if task.status == 'in_progress' and not task.started_at:
                task.started_at = timezone.now()
            elif task.status == 'completed' and not task.completed_at:
                task.completed_at = timezone.now()
            
            if task.passed_to:
                task.status = 'passed'
                task.workflow_notes = f"{task.workflow_notes or ''}\nPassed from {request.employee.get_position_display()} to {task.passed_to.get_position_display()}"
            
            task.save()
            
            messages.success(request, f'Task "{task.task_number}" updated successfully!', extra_tags='permanent')
            
            if task.passed_to:
                messages.info(request, f'Task passed to {task.passed_to.employee_name} ({task.passed_to.get_position_display()})', extra_tags='permanent')
            
            return redirect('employee_dashboard')
    else:
        form = TaskUpdateForm(instance=task)
    
    next_employees = Employee.objects.filter(
        is_active=True
    ).exclude(
        id=request.employee.id
    ).order_by('position', 'employee_name')
    
    context = {
        'form': form,
        'task': task,
        'employee': request.employee,
        'next_employees': next_employees
    }
    
    return render(request, 'employee/task_update.html', context)


# ==========================================
# PRODUCT VIEWS (INVENTORY ADMIN + SUPER ADMIN)
# ==========================================

@login_required
@inventory_admin_required
def product_list(request):
    """List all products"""
    products = Product.objects.all().order_by('item_name')
    
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(item_name__icontains=search_query) |
            Q(unit__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    context = {
        'products': products,
        'search_query': search_query,
    }
    
    return render(request, 'inventory/product_list.html', context)


@login_required
@inventory_admin_required
def product_create(request):
    """Create new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            
            InventoryBalance.objects.create(
                product=product,
                unit=product.unit
            )
            
            log_activity(request.user, 'create', f'Created product: {product.item_name}', 'inventory')
            messages.success(request, f'Product "{product.item_name}" created successfully!', extra_tags='permanent')
            return redirect('product_list')
    else:
        form = ProductForm()
    
    return render(request, 'inventory/product_form.html', {
        'form': form,
        'title': 'Add New Product'
    })


@login_required
@inventory_admin_required
def product_update(request, pk):
    """Update existing product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'update', f'Updated product: {product.item_name}', 'inventory')
            messages.success(request, f'Product "{product.item_name}" updated successfully!', extra_tags='permanent')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'inventory/product_form.html', {
        'form': form,
        'title': 'Edit Product',
        'product': product
    })


@login_required
@inventory_admin_required
def product_delete(request, pk):
    """Delete product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product_name = product.item_name
        product.delete()
        log_activity(request.user, 'delete', f'Deleted product: {product_name}', 'inventory')
        messages.success(request, f'Product "{product_name}" deleted successfully!', extra_tags='permanent')
        return redirect('product_list')
    
    return render(request, 'inventory/product_confirm_delete.html', {
        'product': product
    })


# ==========================================
# STOCK IN VIEWS (INVENTORY ADMIN + SUPER ADMIN)
# ==========================================

@login_required
@inventory_admin_required
def stock_in_list(request):
    """List all stock in records with pagination"""
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    
    stock_ins = StockIn.objects.select_related('product', 'admin').order_by('-date_in', '-created_at')
    
    # Filter by date range
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date and end_date:
        stock_ins = stock_ins.filter(date_in__range=[start_date, end_date])
    
    # Search filter
    search = request.GET.get('search')
    if search:
        stock_ins = stock_ins.filter(product__item_name__icontains=search)
    
    # Get total count before pagination
    total_count = stock_ins.count()
    
    # Pagination - 50 items per page
    paginator = Paginator(stock_ins, 50)
    page = request.GET.get('page', 1)
    
    try:
        stock_ins_page = paginator.page(page)
    except PageNotAnInteger:
        stock_ins_page = paginator.page(1)
    except EmptyPage:
        stock_ins_page = paginator.page(paginator.num_pages)
    
    context = {
        'stock_ins': stock_ins_page,
        'start_date': start_date,
        'end_date': end_date,
        'search': search,
        'total_count': total_count,
        'paginator': paginator,
        'page_obj': stock_ins_page,
    }
    
    return render(request, 'inventory/stock_in_list.html', context)


@login_required
@inventory_admin_required
def stock_in_create(request):
    """Create new stock in record"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if request.method == 'POST':
        form = StockInForm(request.POST)
        if form.is_valid():
            stock_in = form.save(commit=False)
            stock_in.admin = admin_profile
            stock_in.save()
            
            messages.success(request, f'Stock in for "{stock_in.product.item_name}" recorded successfully!', extra_tags='permanent')
            return redirect('stock_in_list')
    else:
        form = StockInForm(initial={'date_in': date.today()})
    
    return render(request, 'inventory/stock_in_form.html', {'form': form})


# ==========================================
# STOCK OUT VIEWS (INVENTORY ADMIN + SUPER ADMIN)
# ==========================================

@login_required
@inventory_admin_required
def stock_out_list(request):
    """List all stock out records with pagination"""
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    
    stock_outs = StockOut.objects.select_related('product', 'admin').order_by('-date_out', '-created_at')
    
    # Filter by date range
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date and end_date:
        stock_outs = stock_outs.filter(date_out__range=[start_date, end_date])
    
    # Search filter
    search = request.GET.get('search')
    if search:
        stock_outs = stock_outs.filter(product__item_name__icontains=search)
    
    # Get total count before pagination
    total_count = stock_outs.count()
    
    # Pagination - 50 items per page
    paginator = Paginator(stock_outs, 50)
    page = request.GET.get('page', 1)
    
    try:
        stock_outs_page = paginator.page(page)
    except PageNotAnInteger:
        stock_outs_page = paginator.page(1)
    except EmptyPage:
        stock_outs_page = paginator.page(paginator.num_pages)
    
    context = {
        'stock_outs': stock_outs_page,
        'start_date': start_date,
        'end_date': end_date,
        'search': search,
        'total_count': total_count,
        'paginator': paginator,
        'page_obj': stock_outs_page,
    }
    
    return render(request, 'inventory/stock_out_list.html', context)


@login_required
@inventory_admin_required
def stock_out_create(request):
    """Create new stock out record"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if request.method == 'POST':
        form = StockOutForm(request.POST)
        if form.is_valid():
            stock_out = form.save(commit=False)
            stock_out.admin = admin_profile
            
            try:
                balance = InventoryBalance.objects.get(product=stock_out.product)
                if balance.quantity_unit < stock_out.quantity:
                    messages.error(request, f'Insufficient stock! Available: {balance.quantity_unit} {stock_out.unit}', extra_tags='permanent')
                    return render(request, 'inventory/stock_out_form.html', {'form': form})
            except InventoryBalance.DoesNotExist:
                messages.error(request, 'Product has no inventory balance!', extra_tags='permanent')
                return render(request, 'inventory/stock_out_form.html', {'form': form})
            
            stock_out.save()
            messages.success(request, f'Stock out for "{stock_out.product.item_name}" recorded successfully!', extra_tags='permanent')
            return redirect('stock_out_list')
    else:
        form = StockOutForm(initial={'date_out': date.today()})
    
    return render(request, 'inventory/stock_out_form.html', {'form': form})


# ==========================================
# INVENTORY BALANCE VIEWS (INVENTORY ADMIN + SUPER ADMIN)
# ==========================================

@login_required
@inventory_admin_required
def inventory_balance_list(request):
    """List all inventory balances"""
    balances = InventoryBalance.objects.select_related('product').order_by('product__item_name')
    
    filter_type = request.GET.get('filter', 'all')
    
    if filter_type == 'low_stock':
        balances = balances.filter(quantity_unit__lt=F('min_stock'))
    elif filter_type == 'out_of_stock':
        balances = balances.filter(quantity_unit__lte=0)
    
    search = request.GET.get('search')
    if search:
        balances = balances.filter(product__item_name__icontains=search)
    
    context = {
        'balances': balances,
        'filter_type': filter_type,
        'search': search,
    }
    
    return render(request, 'inventory/inventory_balance_list.html', context)


@login_required
@inventory_admin_required
def inventory_balance_update(request, pk):
    """Update inventory balance settings"""
    balance = get_object_or_404(InventoryBalance, pk=pk)
    
    if request.method == 'POST':
        form = InventoryBalanceForm(request.POST, instance=balance)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'update', f'Updated inventory settings: {balance.product.item_name}', 'inventory')
            messages.success(request, f'Inventory settings for "{balance.product.item_name}" updated!', extra_tags='permanent')
            return redirect('inventory_balance_list')
    else:
        form = InventoryBalanceForm(instance=balance)
    
    return render(request, 'inventory/inventory_balance_form.html', {
        'form': form,
        'balance': balance
    })


# ==========================================
# MATERIAL REQUEST VIEWS (UPDATED WITH NOTIFICATIONS)
# ==========================================

@login_required
def request_list(request):
    """List all requisition requests (role-based filtering)"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if admin_profile.role == 'department_admin':
        all_requests = Request.objects.filter(admin_dep=admin_profile)
    elif admin_profile.role == 'inventory_admin':
        all_requests = Request.objects.all()
    else:
        all_requests = Request.objects.all()
    
    requests = all_requests.select_related('employee', 'product', 'admin_dep').order_by('-date_requested')
    
    status_filter = request.GET.get('status', 'all')
    if status_filter != 'all':
        requests = requests.filter(status=status_filter)
    
    search = request.GET.get('search')
    if search:
        requests = requests.filter(
            Q(employee__employee_name__icontains=search) |
            Q(product__item_name__icontains=search)
        )
    
    # Calculate statistics for charts
    # Status statistics
    status_stats = {
        'pending': all_requests.filter(status='Pending').count(),
        'approved_dep': all_requests.filter(status='Approved_Dep').count(),
        'completed': all_requests.filter(status='Completed').count(),
        'denied': all_requests.filter(status='Denied').count(),
    }
    
    # Timeline data (last 7 days)
    from datetime import datetime, timedelta
    import json
    today = timezone.now().date()
    timeline_labels = []
    timeline_data = []
    
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        timeline_labels.append(day.strftime('%m/%d'))
        count = all_requests.filter(date_requested__date=day).count()
        timeline_data.append(count)
    
    # Top 5 requested products
    product_stats = all_requests.values('product__item_name').annotate(
        total_quantity=Sum('quantity')
    ).order_by('-total_quantity')[:5]
    
    product_labels = [stat['product__item_name'] for stat in product_stats]
    product_data = [float(stat['total_quantity']) for stat in product_stats]
    
    # Requests by department
    department_stats = all_requests.values('admin_dep__department').annotate(
        count=Count('id')
    ).order_by('-count')
    
    department_labels = [stat['admin_dep__department'] for stat in department_stats]
    department_data = [stat['count'] for stat in department_stats]
    
    context = {
        'requests': requests,
        'status_filter': status_filter,
        'search': search,
        'status_stats': status_stats,
        'timeline_labels': json.dumps(timeline_labels),
        'timeline_data': json.dumps(timeline_data),
        'product_labels': json.dumps(product_labels),
        'product_data': json.dumps(product_data),
        'department_labels': json.dumps(department_labels),
        'department_data': json.dumps(department_data),
    }
    
    return render(request, 'inventory/request_list.html', context)


@login_required
@department_admin_required
def request_create(request):
    """Create new requisition request"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if request.method == 'POST':
        form = RequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.admin_dep = admin_profile
            req.save()
            
            # Notify Inventory Admin and Super Admin
            notify_super_admin(
                sender=admin_profile,
                notification_type='material_request',
                title=f"New Material Request: {req.request_number}",
                message=f"{req.employee.employee_name} requested {req.quantity} {req.product.unit} of {req.product.item_name}",
                link=f"/requests/{req.pk}/"
            )
            
            messages.success(request, f'Request for "{req.product.item_name}" submitted successfully! Inventory Admin and Super Admin have been notified.', extra_tags='permanent')
            return redirect('request_list')
    else:
        form = RequestForm()
    
    return render(request, 'inventory/request_form.html', {'form': form})


@login_required
def request_detail(request, pk):
    """View request details"""
    req = get_object_or_404(
        Request.objects.select_related('employee', 'product', 'admin_dep', 'approved_by'),
        pk=pk
    )
    
    return render(request, 'inventory/request_detail.html', {'request': req})


@login_required
def request_notify_super_admin(request, pk):
    """Inventory Admin notifies Super Admin about a request"""
    req = get_object_or_404(Request, pk=pk)
    admin_profile = get_or_create_admin_profile(request.user)
    
    # Only Inventory Admin can notify
    if admin_profile.role != 'inventory_admin':
        messages.error(request, 'Only Inventory Admin can notify Super Admin.', extra_tags='permanent')
        return redirect('request_detail', pk=pk)
    
    # Create notification
    notify_super_admin(
        sender=admin_profile,
        notification_type='material_request',
        title=f"🔔 Approval Needed: {req.request_number}",
        message=f"Inventory Admin recommends approval for {req.quantity} {req.product.unit} of {req.product.item_name}. Current stock: {req.product.current_stock}",
        link=f"/requests/{req.pk}/approve/"
    )
    
    log_activity(request.user, 'create', f'Notified Super Admin about request: {req.request_number}', 'requisition')
    messages.success(request, f'Super Admin has been notified about request {req.request_number}!', extra_tags='permanent')
    
    return redirect('request_detail', pk=pk)


@login_required
def request_approve(request, pk):
    """Approve or deny requisition request (Only Super Admin)"""
    req = get_object_or_404(Request, pk=pk)
    admin_profile = get_or_create_admin_profile(request.user)
    
    if admin_profile.role == 'department_admin':
        messages.error(request, 'Department Admins cannot approve material requests.', extra_tags='permanent')
        return redirect('request_detail', pk=pk)
    
    if admin_profile.role == 'inventory_admin':
        messages.error(request, 'Inventory Admins can review requests but only Super Admin can approve.', extra_tags='permanent')
        return redirect('request_detail', pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '')
        
        if action == 'approve':
            if admin_profile.role == 'super_admin':
                try:
                    balance = InventoryBalance.objects.get(product=req.product)
                    if balance.quantity_unit >= req.quantity:
                        StockOut.objects.create(
                            product=req.product,
                            admin=admin_profile,
                            unit=req.product.unit,
                            quantity=req.quantity,
                            date_out=date.today(),
                            remarks=f"Request {req.request_number} - {req.employee.employee_name}"
                        )
                        req.status = 'Completed'
                        log_activity(request.user, 'approve', f'Completed request: {req.request_number}', 'requisition')
                        messages.success(request, f'Request {req.request_number} completed!', extra_tags='permanent')
                    else:
                        messages.error(request, f'Insufficient stock! Available: {balance.quantity_unit}', extra_tags='permanent')
                        return redirect('request_approve', pk=pk)
                except InventoryBalance.DoesNotExist:
                    messages.error(request, 'Product has no inventory balance!', extra_tags='permanent')
                    return redirect('request_approve', pk=pk)
                
                req.approved_by = admin_profile
                req.approved_date = timezone.now()
                req.remarks = remarks
                req.save()
        
        elif action == 'deny':
            req.status = 'Denied'
            req.remarks = remarks
            req.save()
            log_activity(request.user, 'deny', f'Denied request: {req.request_number}', 'requisition')
            messages.warning(request, f'Request {req.request_number} denied.', extra_tags='permanent')
        
        return redirect('request_list')
    
    return render(request, 'inventory/request_approve.html', {'request': req})


# ==========================================
# MACHINE REQUEST VIEWS (UPDATED - INVENTORY ADMIN CAN VIEW)
# ==========================================

@login_required
def machine_request_list(request):
    """List all machine requests (role-based filtering)"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if admin_profile.role == 'department_admin':
        all_machine_requests = MachineRequest.objects.filter(requested_by=admin_profile)
    else:
        # Both Inventory Admin and Super Admin can see all
        all_machine_requests = MachineRequest.objects.all()
    
    # Calculate statistics
    pending_count = all_machine_requests.filter(status='pending').count()
    approved_count = all_machine_requests.filter(status='approved').count()
    in_progress_count = all_machine_requests.filter(status='in_progress').count()
    completed_count = all_machine_requests.filter(status='completed').count()
    
    machine_requests = all_machine_requests.select_related('requested_by', 'approved_by').order_by('-date_requested')
    
    status_filter = request.GET.get('status', 'all')
    if status_filter != 'all':
        machine_requests = machine_requests.filter(status=status_filter)
    
    context = {
        'machine_requests': machine_requests,
        'status_filter': status_filter,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'in_progress_count': in_progress_count,
        'completed_count': completed_count,
    }
    
    return render(request, 'inventory/machine_request_list.html', context)


@login_required
@department_admin_required
def machine_request_create(request):
    """Create new machine request"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if request.method == 'POST':
        form = MachineRequestForm(request.POST)
        if form.is_valid():
            machine_request = form.save(commit=False)
            machine_request.requested_by = admin_profile
            machine_request.save()
            
            # Notify Super Admin
            notify_super_admin(
                sender=admin_profile,
                notification_type='machine_request',
                title=f"New Machine Request: {machine_request.request_number}",
                message=f"{machine_request.get_request_type_display()} for {machine_request.get_machine_type_display()} - Urgency: {machine_request.get_urgency_display()}",
                link=f"/machine-requests/{machine_request.pk}/"
            )
            
            messages.success(request, f'Machine request "{machine_request.request_number}" submitted successfully! Super Admin has been notified.', extra_tags='permanent')
            return redirect('machine_request_list')
    else:
        form = MachineRequestForm()
    
    return render(request, 'inventory/machine_request_form.html', {'form': form})


@login_required
def machine_request_detail(request, pk):
    """View machine request details"""
    machine_request = get_object_or_404(
        MachineRequest.objects.select_related('requested_by', 'approved_by'),
        pk=pk
    )
    
    return render(request, 'inventory/machine_request_detail.html', {'machine_request': machine_request})


@login_required
def machine_request_notify_super_admin(request, pk):
    """Inventory Admin notifies Super Admin about a machine request"""
    machine_req = get_object_or_404(MachineRequest, pk=pk)
    admin_profile = get_or_create_admin_profile(request.user)
    
    # Only Inventory Admin can notify
    if admin_profile.role != 'inventory_admin':
        messages.error(request, 'Only Inventory Admin can notify Super Admin.', extra_tags='permanent')
        return redirect('machine_request_detail', pk=pk)
    
    # Create notification
    notify_super_admin(
        sender=admin_profile,
        notification_type='machine_request',
        title=f"🔔 Machine Request Needs Review: {machine_req.request_number}",
        message=f"Inventory Admin recommends review for {machine_req.get_request_type_display()} - {machine_req.get_machine_type_display()}. Urgency: {machine_req.get_urgency_display()}",
        link=f"/machine-requests/{machine_req.pk}/approve/"
    )
    
    log_activity(request.user, 'create', f'Notified Super Admin about machine request: {machine_req.request_number}', 'machine_request')
    messages.success(request, f'Super Admin has been notified about machine request {machine_req.request_number}!', extra_tags='permanent')
    
    return redirect('machine_request_detail', pk=pk)


@login_required
@super_admin_required
def machine_request_approve(request, pk):
    """Approve or deny machine request (Super Admin only)"""
    machine_request = get_object_or_404(MachineRequest, pk=pk)
    admin_profile = get_or_create_admin_profile(request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '')
        
        if action == 'approve':
            machine_request.status = 'approved'
            machine_request.approved_by = admin_profile
            machine_request.approved_date = timezone.now()
            machine_request.remarks = remarks
            machine_request.save()
            
            log_activity(request.user, 'approve', f'Approved machine request: {machine_request.request_number}', 'machine_request')
            messages.success(request, f'Machine request {machine_request.request_number} approved!', extra_tags='permanent')
        
        elif action == 'deny':
            machine_request.status = 'denied'
            machine_request.remarks = remarks
            machine_request.save()
            
            log_activity(request.user, 'deny', f'Denied machine request: {machine_request.request_number}', 'machine_request')
            messages.warning(request, f'Machine request {machine_request.request_number} denied.', extra_tags='permanent')
        
        elif action == 'complete':
            machine_request.status = 'completed'
            machine_request.completion_date = timezone.now()
            machine_request.remarks = remarks
            machine_request.save()
            
            log_activity(request.user, 'update', f'Completed machine request: {machine_request.request_number}', 'machine_request')
            messages.success(request, f'Machine request {machine_request.request_number} marked as completed!', extra_tags='permanent')
        
        return redirect('machine_request_list')
    
    return render(request, 'inventory/machine_request_approve.html', {'machine_request': machine_request})


# ==========================================
# EMPLOYEE TASK VIEWS
# ==========================================

@login_required
@department_admin_required
def employee_task_list(request):
    """List all employee tasks (Better organization)"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    all_tasks = EmployeeTask.objects.select_related('assigned_to', 'created_by', 'passed_to').order_by('-created_at')
    
    status_filter = request.GET.get('status', 'all')
    if status_filter != 'all':
        all_tasks = all_tasks.filter(status=status_filter)
    
    employee_filter = request.GET.get('employee')
    if employee_filter:
        all_tasks = all_tasks.filter(assigned_to_id=employee_filter)
    
    employees = Employee.objects.filter(is_active=True).order_by('employee_name')
    
    pending_tasks = all_tasks.filter(status='pending')
    in_progress_tasks = all_tasks.filter(status='in_progress')
    completed_tasks = all_tasks.filter(status='completed')
    passed_tasks = all_tasks.filter(status='passed')
    
    context = {
        'all_tasks': all_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'completed_tasks': completed_tasks,
        'passed_tasks': passed_tasks,
        'status_filter': status_filter,
        'employee_filter': employee_filter,
        'employees': employees,
    }
    
    return render(request, 'inventory/employee_task_list.html', context)


@login_required
@department_admin_required
def employee_task_create(request):
    """Create new employee task"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if request.method == 'POST':
        form = EmployeeTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = admin_profile
            task.save()
            
            log_activity(request.user, 'create', f'Created task: {task.task_number}', 'task')
            messages.success(request, f'Task "{task.task_number}" assigned successfully!', extra_tags='permanent')
            return redirect('employee_task_list')
    else:
        form = EmployeeTaskForm()
    
    return render(request, 'inventory/employee_task_form.html', {'form': form})


@login_required
@department_admin_required
def employee_task_detail(request, pk):
    """Admin view task details"""
    task = get_object_or_404(
        EmployeeTask.objects.select_related('assigned_to', 'created_by', 'passed_to'),
        pk=pk
    )
    
    return render(request, 'inventory/employee_task_detail.html', {'task': task})


@employee_login_required
def employee_task_detail_employee(request, pk):
    """Employee view task details"""
    task = get_object_or_404(EmployeeTask, pk=pk, assigned_to=request.employee)
    
    return render(request, 'employee/task_detail.html', {'task': task})


@employee_login_required
def employee_task_update(request, pk):
    """Employee update their task"""
    task = get_object_or_404(EmployeeTask, pk=pk, assigned_to=request.employee)
    
    if request.method == 'POST':
        form = TaskUpdateForm(request.POST, instance=task)
        if form.is_valid():
            task = form.save(commit=False)
            
            if task.status == 'in_progress' and not task.started_at:
                task.started_at = timezone.now()
            elif task.status == 'completed' and not task.completed_at:
                task.completed_at = timezone.now()
            
            if task.passed_to:
                task.status = 'passed'
                task.workflow_notes = f"{task.workflow_notes or ''}\nPassed from {request.employee.get_position_display()} to {task.passed_to.get_position_display()}"
            
            task.save()
            
            messages.success(request, f'Task "{task.task_number}" updated successfully!', extra_tags='permanent')
            
            if task.passed_to:
                messages.info(request, f'Task passed to {task.passed_to.employee_name} ({task.passed_to.get_position_display()})', extra_tags='permanent')
            
            return redirect('employee_dashboard')
    else:
        form = TaskUpdateForm(instance=task)
    
    next_employees = Employee.objects.filter(
        is_active=True
    ).exclude(
        id=request.employee.id
    ).order_by('position', 'employee_name')
    
    context = {
        'form': form,
        'task': task,
        'next_employees': next_employees
    }
    
    return render(request, 'employee/task_update.html', context)


# ==========================================
# EMPLOYEE MANAGEMENT VIEWS
# ==========================================

@login_required
def employee_list(request):
    """List all employees"""
    employees = Employee.objects.filter(is_active=True).order_by('employee_name')
    
    search_query = request.GET.get('search', '')
    if search_query:
        employees = employees.filter(
            Q(employee_name__icontains=search_query) |
            Q(staff_id__icontains=search_query) |
            Q(department__icontains=search_query) |
            Q(position__icontains=search_query)
        )
    
    department = request.GET.get('department')
    if department:
        employees = employees.filter(department=department)
    
    departments = Employee.objects.values_list('department', flat=True).distinct()
    
    context = {
        'employees': employees,
        'search_query': search_query,
        'departments': departments,
        'selected_department': department,
    }
    
    return render(request, 'inventory/employee_list.html', context)


@login_required
@department_admin_required
def employee_create(request):
    """Create new employee"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            employee = form.save(commit=False)
            employee.admin = admin_profile
            employee.save()
            
            log_activity(request.user, 'create', f'Created employee: {employee.employee_name} ({employee.staff_id})', 'employee')
            messages.success(request, f'Employee "{employee.employee_name}" added successfully!', extra_tags='permanent')
            return redirect('employee_list')
    else:
        form = EmployeeForm()
    
    return render(request, 'inventory/employee_form.html', {
        'form': form,
        'title': 'Add New Employee'
    })


@login_required
def employee_update(request, pk):
    """Update employee"""
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'update', f'Updated employee: {employee.employee_name}', 'employee')
            messages.success(request, f'Employee "{employee.employee_name}" updated successfully!', extra_tags='permanent')
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)
    
    return render(request, 'inventory/employee_form.html', {
        'form': form,
        'title': 'Edit Employee',
        'employee': employee
    })


@login_required
def employee_detail(request, pk):
    """View employee details"""
    employee = get_object_or_404(Employee, pk=pk)
    requests = employee.requests.all().order_by('-date_requested')[:10]
    tasks = employee.tasks.all().order_by('-created_at')[:10]
    
    context = {
        'employee': employee,
        'requests': requests,
        'tasks': tasks,
    }
    
    return render(request, 'inventory/employee_detail.html', context)


# ==========================================
# ACTIVITY LOG VIEWS (SUPER ADMIN ONLY)
# ==========================================

@login_required
@super_admin_required
def activity_log_list(request):
    """View activity logs (SUPER ADMIN ONLY)"""
    from django.utils import timezone
    from datetime import timedelta
    
    logs = ActivityLog.objects.all().select_related('user').order_by('-timestamp')
    
    module_filter = request.GET.get('module', 'all')
    if module_filter != 'all':
        logs = logs.filter(module=module_filter)
    
    action_filter = request.GET.get('action', 'all')
    if action_filter != 'all':
        logs = logs.filter(action=action_filter)
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    if start_date and end_date:
        logs = logs.filter(timestamp__range=[start_date, end_date])
    
    # Calculate statistics
    total_logs = logs.count()
    
    # Activities today
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    activities_today = ActivityLog.objects.filter(timestamp__gte=today_start).count()
    
    # Unique active users (from all logs, not just filtered)
    active_users = ActivityLog.objects.values('user').distinct().count()
    
    from django.core.paginator import Paginator
    paginator = Paginator(logs, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'logs': page_obj,
        'module_filter': module_filter,
        'action_filter': action_filter,
        'start_date': start_date,
        'end_date': end_date,
        'total_logs': total_logs,
        'activities_today': activities_today,
        'active_users': active_users,
    }
    
    return render(request, 'inventory/activity_log_list.html', context)


# ==========================================
# SUPPLIER VIEWS (INVENTORY ADMIN + SUPER ADMIN)
# ==========================================

@login_required
@inventory_admin_required
def supplier_list(request):
    """List all suppliers"""
    suppliers = Supplier.objects.all().order_by('supplier_name')
    
    search_query = request.GET.get('search', '')
    if search_query:
        suppliers = suppliers.filter(
            Q(supplier_name__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    is_active = request.GET.get('is_active', 'all')
    if is_active != 'all':
        suppliers = suppliers.filter(is_active=(is_active == 'true'))
    
    context = {
        'suppliers': suppliers,
        'search_query': search_query,
        'is_active': is_active,
    }
    
    return render(request, 'inventory/supplier_list.html', context)


@login_required
@inventory_admin_required
def supplier_create(request):
    """Create new supplier"""
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            supplier = form.save()
            log_activity(request.user, 'create', f'Created supplier: {supplier.supplier_name}', 'supplier')
            messages.success(request, f'Supplier "{supplier.supplier_name}" created successfully!', extra_tags='permanent')
            return redirect('supplier_list')
    else:
        form = SupplierForm()
    
    return render(request, 'inventory/supplier_form.html', {
        'form': form,
        'title': 'Add New Supplier'
    })


@login_required
@inventory_admin_required
def supplier_update(request, pk):
    """Update supplier"""
    supplier = get_object_or_404(Supplier, pk=pk)
    
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'update', f'Updated supplier: {supplier.supplier_name}', 'supplier')
            messages.success(request, f'Supplier "{supplier.supplier_name}" updated successfully!', extra_tags='permanent')
            return redirect('supplier_list')
    else:
        form = SupplierForm(instance=supplier)
    
    return render(request, 'inventory/supplier_form.html', {
        'form': form,
        'title': 'Edit Supplier',
        'supplier': supplier
    })


@login_required
@inventory_admin_required
def supplier_detail(request, pk):
    """Supplier detail with purchase history"""
    supplier = get_object_or_404(Supplier, pk=pk)
    purchase_orders = supplier.purchase_orders.all().order_by('-order_date')[:10]
    
    total_orders = supplier.purchase_orders.count()
    total_spent = supplier.total_amount_spent
    pending_orders = supplier.purchase_orders.filter(
        status__in=['Draft', 'Submitted', 'Approved']
    ).count()
    
    context = {
        'supplier': supplier,
        'purchase_orders': purchase_orders,
        'total_orders': total_orders,
        'total_spent': total_spent,
        'pending_orders': pending_orders,
    }
    
    return render(request, 'inventory/supplier_detail.html', context)


@login_required
@inventory_admin_required
def supplier_delete(request, pk):
    """Delete supplier"""
    supplier = get_object_or_404(Supplier, pk=pk)
    
    if request.method == 'POST':
        supplier_name = supplier.supplier_name
        supplier.delete()
        log_activity(request.user, 'delete', f'Deleted supplier: {supplier_name}', 'supplier')
        messages.success(request, f'Supplier "{supplier_name}" deleted successfully!', extra_tags='permanent')
        return redirect('supplier_list')
    
    return render(request, 'inventory/supplier_confirm_delete.html', {
        'supplier': supplier
    })


# ==========================================
# PURCHASE ORDER VIEWS
# ==========================================

@login_required
@inventory_admin_required
def purchase_order_list(request):
    """List all purchase orders"""
    purchase_orders = PurchaseOrder.objects.select_related(
        'supplier', 'admin'
    ).order_by('-order_date', '-created_at')
    
    status_filter = request.GET.get('status', 'all')
    if status_filter != 'all':
        purchase_orders = purchase_orders.filter(status=status_filter)
    
    supplier_id = request.GET.get('supplier')
    if supplier_id:
        purchase_orders = purchase_orders.filter(supplier_id=supplier_id)
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date and end_date:
        purchase_orders = purchase_orders.filter(order_date__range=[start_date, end_date])
    
    suppliers = Supplier.objects.filter(is_active=True)
    
    # Calculate statistics for each status
    all_pos = PurchaseOrder.objects.all()
    approved_count = all_pos.filter(status='Approved').count()
    received_count = all_pos.filter(status='Received').count()
    cancelled_count = all_pos.filter(status='Cancelled').count()
    total_count = all_pos.count()
    
    context = {
        'purchase_orders': purchase_orders,
        'status_filter': status_filter,
        'suppliers': suppliers,
        'start_date': start_date,
        'end_date': end_date,
        'approved_count': approved_count,
        'received_count': received_count,
        'cancelled_count': cancelled_count,
        'total_count': total_count,
    }
    
    return render(request, 'inventory/purchase_order_list.html', context)


@login_required
@inventory_admin_required
def purchase_order_create(request):
    """Create new purchase order"""
    admin_profile = get_or_create_admin_profile(request.user)
    
    if request.method == 'POST':
        form = PurchaseOrderForm(request.POST)
        formset = PurchaseOrderItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            purchase_order = form.save(commit=False)
            purchase_order.admin = admin_profile
            purchase_order.save()
            
            items = formset.save(commit=False)
            for item in items:
                item.purchase_order = purchase_order
                item.save()
            
            for item in formset.deleted_objects:
                item.delete()
            
            # Notify Super Admin
            notify_super_admin(
                sender=admin_profile,
                notification_type='purchase_order',
                title=f"New Purchase Order: {purchase_order.order_number}",
                message=f"PO created for {purchase_order.supplier.supplier_name} - Total: ${purchase_order.total_amount:,.2f}",
                link=f"/purchase-orders/{purchase_order.pk}/"
            )
            
            log_activity(request.user, 'create', f'Created purchase order: {purchase_order.order_number}', 'purchase_order')
            messages.success(request, f'Purchase Order "{purchase_order.order_number}" created successfully! Super Admin has been notified for approval.', extra_tags='permanent')
            return redirect('purchase_order_detail', pk=purchase_order.pk)
    else:
        form = PurchaseOrderForm(initial={'order_date': date.today()})
        formset = PurchaseOrderItemFormSet()
    
    context = {
        'form': form,
        'formset': formset,
        'title': 'Create Purchase Order'
    }
    
    return render(request, 'inventory/purchase_order_form.html', context)


@login_required
@inventory_admin_required
def purchase_order_detail(request, pk):
    """Purchase order detail"""
    purchase_order = get_object_or_404(
        PurchaseOrder.objects.select_related('supplier', 'admin'),
        pk=pk
    )
    items = purchase_order.items.select_related('product').all()
    
    context = {
        'purchase_order': purchase_order,
        'items': items,
    }
    
    return render(request, 'inventory/purchase_order_detail.html', context)


@login_required
@inventory_admin_required
def purchase_order_update(request, pk):
    """Update purchase order"""
    purchase_order = get_object_or_404(PurchaseOrder, pk=pk)
    
    if purchase_order.status not in ['Draft', 'Submitted']:
        messages.error(request, 'Only draft or submitted orders can be edited!', extra_tags='permanent')
        return redirect('purchase_order_detail', pk=pk)
    
    if request.method == 'POST':
        form = PurchaseOrderForm(request.POST, instance=purchase_order)
        formset = PurchaseOrderItemFormSet(request.POST, instance=purchase_order)
        
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            
            log_activity(request.user, 'update', f'Updated purchase order: {purchase_order.order_number}', 'purchase_order')
            messages.success(request, f'Purchase Order "{purchase_order.order_number}" updated successfully!', extra_tags='permanent')
            return redirect('purchase_order_detail', pk=purchase_order.pk)
    else:
        form = PurchaseOrderForm(instance=purchase_order)
        formset = PurchaseOrderItemFormSet(instance=purchase_order)
    
    context = {
        'form': form,
        'formset': formset,
        'title': 'Edit Purchase Order',
        'purchase_order': purchase_order
    }
    
    return render(request, 'inventory/purchase_order_form.html', context)


@login_required
@super_admin_required
def purchase_order_approve(request, pk):
    """Approve purchase order (SUPER ADMIN ONLY)"""
    purchase_order = get_object_or_404(PurchaseOrder, pk=pk)
    admin_profile = get_or_create_admin_profile(request.user)
    
    if purchase_order.status in ['Draft', 'Submitted']:
        purchase_order.status = 'Approved'
        purchase_order.save()
        log_activity(request.user, 'approve', f'Approved purchase order: {purchase_order.order_number}', 'purchase_order')
        messages.success(request, f'Purchase Order "{purchase_order.order_number}" approved successfully!', extra_tags='permanent')
    else:
        messages.error(request, 'Only draft or submitted orders can be approved!', extra_tags='permanent')
    
    return redirect('purchase_order_detail', pk=pk)


@login_required
@inventory_admin_required
def purchase_order_receive(request, pk):
    """Receive purchase order and add to stock"""
    purchase_order = get_object_or_404(PurchaseOrder, pk=pk)
    admin_profile = get_or_create_admin_profile(request.user)
    
    success, message = purchase_order.receive_order(admin_profile)
    
    if success:
        messages.success(request, message, extra_tags='permanent')
    else:
        messages.error(request, message, extra_tags='permanent')
    
    return redirect('purchase_order_detail', pk=pk)


@login_required
@inventory_admin_required
def purchase_order_cancel(request, pk):
    """Cancel purchase order"""
    purchase_order = get_object_or_404(PurchaseOrder, pk=pk)
    
    if purchase_order.status == 'Received':
        messages.error(request, 'Cannot cancel a received order!', extra_tags='permanent')
    else:
        purchase_order.status = 'Cancelled'
        purchase_order.save()
        log_activity(request.user, 'update', f'Cancelled purchase order: {purchase_order.order_number}', 'purchase_order')
        messages.warning(request, f'Purchase Order "{purchase_order.order_number}" cancelled.', extra_tags='permanent')
    
    return redirect('purchase_order_detail', pk=pk)


@login_required
@inventory_admin_required
def purchase_order_delete(request, pk):
    """Delete purchase order"""
    purchase_order = get_object_or_404(PurchaseOrder, pk=pk)
    
    if purchase_order.status != 'Draft':
        messages.error(request, 'Only draft orders can be deleted!', extra_tags='permanent')
        return redirect('purchase_order_detail', pk=pk)
    
    if request.method == 'POST':
        order_number = purchase_order.order_number
        purchase_order.delete()
        log_activity(request.user, 'delete', f'Deleted purchase order: {order_number}', 'purchase_order')
        messages.success(request, f'Purchase Order "{order_number}" deleted successfully!', extra_tags='permanent')
        return redirect('purchase_order_list')
    
    return render(request, 'inventory/purchase_order_confirm_delete.html', {
        'purchase_order': purchase_order
    })


# ==========================================
# REPORTS VIEW
# ==========================================

@login_required
def reports_view(request):
    """Generate reports and statistics"""
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if not start_date or not end_date:
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
    else:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    stock_ins = StockIn.objects.filter(date_in__range=[start_date, end_date])
    stock_outs = StockOut.objects.filter(date_out__range=[start_date, end_date])
    
    total_stock_in = stock_ins.aggregate(total=Sum('quantity'))['total'] or 0
    total_stock_out = stock_outs.aggregate(total=Sum('quantity'))['total'] or 0
    
    requests = Request.objects.filter(date_requested__range=[start_date, end_date])
    request_stats = requests.values('status').annotate(count=Count('id'))
    
    purchase_orders = PurchaseOrder.objects.filter(order_date__range=[start_date, end_date])
    total_po_amount = purchase_orders.aggregate(total=Sum('total_amount'))['total'] or 0
    
    low_stock_items = InventoryBalance.objects.filter(
        quantity_unit__lt=F('min_stock')
    ).select_related('product')
    
    top_products = Request.objects.filter(
        date_requested__range=[start_date, end_date]
    ).values('product__item_name').annotate(
        total_qty=Sum('quantity'),
        count=Count('id')
    ).order_by('-total_qty')[:10]
    
    context = {
        'start_date': start_date,
        'end_date': end_date,
        'total_stock_in': total_stock_in,
        'total_stock_out': total_stock_out,
        'request_stats': request_stats,
        'low_stock_items': low_stock_items,
        'stock_ins': stock_ins[:10],
        'stock_outs': stock_outs[:10],
        'purchase_orders': purchase_orders,
        'total_po_amount': total_po_amount,
        'top_products': top_products,
    }
    
    return render(request, 'reports/reports.html', context)