"""
Django Admin Configuration for Inventory Management System
FIXED: Material Requests now visible in admin panel
Complete admin panel setup with RBAC
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.db.models import Sum
from django.utils import timezone
from .models import (
    Admin, Employee, Product, StockIn, StockOut,
    InventoryBalance, Request, ProcurementPlanning, Conversion,
    Supplier, PurchaseOrder, PurchaseOrderItem, MachineRequest,
    EmployeeTask, ActivityLog
)
from .models import Notification

# ==========================================
# CUSTOM USER ADMIN (WITH ADMIN PROFILE)
# ==========================================

class AdminInline(admin.StackedInline):
    model = Admin
    can_delete = False
    verbose_name_plural = 'Admin Profile'
    fk_name = 'user'
    fields = ('name', 'email', 'role', 'department')


class CustomUserAdmin(BaseUserAdmin):
    inlines = (AdminInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_role')
    
    def get_role(self, obj):
        try:
            return obj.admin_profile.get_role_display()
        except:
            return '-'
    get_role.short_description = 'Role'


# Unregister the default User admin and register custom one
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


# ==========================================
# ADMIN MODEL CONFIGURATION
# ==========================================

@admin.register(Admin)
class AdminAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'role_badge', 'department', 'created_at']
    list_filter = ['role', 'department', 'created_at']
    search_fields = ['name', 'email', 'department']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'name', 'email')
        }),
        ('Role & Department', {
            'fields': ('role', 'department')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def role_badge(self, obj):
        colors = {
            'super_admin': '#e74c3c',
            'department_admin': '#3498db',
            'inventory_admin': '#27ae60',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            colors.get(obj.role, '#95a5a6'),
            obj.get_role_display()
        )
    role_badge.short_description = 'Role'


# ==========================================
# EMPLOYEE MODEL CONFIGURATION
# ==========================================

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_name', 'staff_id', 'position', 'department', 'is_senior_pwd', 'date_added', 'status_badge']
    list_filter = ['position', 'department', 'is_active', 'is_senior_pwd', 'date_added']
    search_fields = ['employee_name', 'staff_id', 'position', 'department']
    ordering = ['-date_added']
    readonly_fields = ['date_added']
    
    fieldsets = (
        ('Employee Information', {
            'fields': ('employee_name', 'staff_id', 'position', 'department')
        }),
        ('Settings', {
            'fields': ('admin', 'is_active', 'is_senior_pwd')
        }),
        ('Timestamps', {
            'fields': ('date_added',),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="background-color: #27ae60; color: white; padding: 3px 10px; border-radius: 3px;">Active</span>'
            )
        return format_html(
            '<span style="background-color: #95a5a6; color: white; padding: 3px 10px; border-radius: 3px;">Inactive</span>'
        )
    status_badge.short_description = 'Status'


# ==========================================
# PRODUCT MODEL CONFIGURATION
# ==========================================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['item_name', 'unit', 'current_stock_display', 'created_at']
    search_fields = ['item_name', 'description']
    ordering = ['item_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Product Information', {
            'fields': ('item_name', 'unit', 'description')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def current_stock_display(self, obj):
        stock = obj.current_stock
        return f"{stock} {obj.unit}"
    current_stock_display.short_description = 'Current Stock'


# ==========================================
# STOCK IN MODEL CONFIGURATION
# ==========================================

@admin.register(StockIn)
class StockInAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity_display', 'date_in', 'admin', 'created_at']
    list_filter = ['date_in', 'admin', 'created_at']
    search_fields = ['product__item_name', 'remarks']
    ordering = ['-date_in', '-created_at']
    date_hierarchy = 'date_in'
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Stock Information', {
            'fields': ('product', 'unit', 'quantity', 'quantity_meters', 'quantity_klg')
        }),
        ('Details', {
            'fields': ('date_in', 'admin', 'remarks')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def quantity_display(self, obj):
        return f"{obj.quantity} {obj.unit}"
    quantity_display.short_description = 'Quantity'


# ==========================================
# STOCK OUT MODEL CONFIGURATION
# ==========================================

@admin.register(StockOut)
class StockOutAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity_display', 'date_out', 'admin', 'created_at']
    list_filter = ['date_out', 'admin', 'created_at']
    search_fields = ['product__item_name', 'remarks']
    ordering = ['-date_out', '-created_at']
    date_hierarchy = 'date_out'
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Stock Information', {
            'fields': ('product', 'unit', 'quantity', 'quantity_meters', 'quantity_klg')
        }),
        ('Details', {
            'fields': ('date_out', 'admin', 'remarks')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def quantity_display(self, obj):
        return f"{obj.quantity} {obj.unit}"
    quantity_display.short_description = 'Quantity'


# ==========================================
# INVENTORY BALANCE MODEL CONFIGURATION
# ==========================================

@admin.register(InventoryBalance)
class InventoryBalanceAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity_unit', 'unit', 'stock_status_badge', 'min_stock', 'last_updated']
    list_filter = ['last_updated']
    search_fields = ['product__item_name']
    readonly_fields = ['last_updated']
    ordering = ['product__item_name']
    
    fieldsets = (
        ('Product', {
            'fields': ('product', 'unit')
        }),
        ('Quantities', {
            'fields': ('opening_inventory', 'quantity_unit', 'quantity_meters', 'quantity_klg')
        }),
        ('Stock Control', {
            'fields': ('min_stock', 'procurement_suggestion')
        }),
        ('Timestamps', {
            'fields': ('last_updated',),
            'classes': ('collapse',)
        }),
    )
    
    def stock_status_badge(self, obj):
        status = obj.stock_status
        if status == 'Out of Stock':
            color = '#e74c3c'
        elif status == 'Low Stock':
            color = '#f39c12'
        else:
            color = '#27ae60'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            status
        )
    stock_status_badge.short_description = 'Status'


# ==========================================
# MATERIAL REQUEST MODEL CONFIGURATION (FIXED - NOW VISIBLE)
# ==========================================

@admin.register(Request)
class MaterialRequestAdmin(admin.ModelAdmin):
    """Material/Product Requisition Requests - FIXED to be visible"""
    list_display = ['request_id_display', 'employee_info', 'product', 'quantity_display', 'status_badge', 'requested_by', 'date_requested']
    list_filter = ['status', 'date_requested', 'admin_dep', 'product']
    search_fields = ['employee__employee_name', 'product__item_name', 'purpose', 'remarks']
    ordering = ['-date_requested']
    date_hierarchy = 'date_requested'
    readonly_fields = ['date_requested']
    
    fieldsets = (
        ('Request Information', {
            'fields': ('employee', 'admin_dep', 'product', 'quantity', 'purpose'),
            'description': 'Basic information about the material request'
        }),
        ('Status & Processing', {
            'fields': ('status', 'remarks'),
            'description': 'Current status and any remarks'
        }),
        ('Approval Information', {
            'fields': ('approved_by', 'approved_date'),
            'description': 'Approval details (filled automatically)',
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('date_requested',),
            'classes': ('collapse',)
        }),
    )
    
    def request_id_display(self, obj):
        return format_html(
            '<strong style="color: #2196f3;">REQ-{:05d}</strong>',
            obj.pk
        )
    request_id_display.short_description = 'Request ID'
    
    def employee_info(self, obj):
        return format_html(
            '{}<br><small style="color: #666;">{}</small>',
            obj.employee.employee_name,
            obj.employee.get_position_display()
        )
    employee_info.short_description = 'Employee'
    
    def quantity_display(self, obj):
        return f"{obj.quantity} {obj.product.unit}"
    quantity_display.short_description = 'Quantity'
    
    def requested_by(self, obj):
        return format_html(
            '{}<br><small style="color: #666;">{}</small>',
            obj.admin_dep.name,
            obj.admin_dep.department
        )
    requested_by.short_description = 'Requested By'
    
    def status_badge(self, obj):
        colors = {
            'Pending': '#f39c12',
            'Approved_Dep': '#3498db',
            'Denied': '#e74c3c',
            'Forwarded_Inv': '#27ae60',
            'Completed': '#16a085',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 12px; border-radius: 3px; font-weight: bold;">{}</span>',
            colors.get(obj.status, '#95a5a6'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    # FIXED: Add actions for bulk operations
    actions = ['approve_requests', 'deny_requests', 'mark_completed']
    
    def approve_requests(self, request, queryset):
        """Bulk approve material requests"""
        updated = queryset.filter(status='Pending').update(
            status='Approved_Dep',
            approved_by=request.user.admin_profile if hasattr(request.user, 'admin_profile') else None,
            approved_date=timezone.now()
        )
        self.message_user(request, f'{updated} request(s) approved.')
    approve_requests.short_description = "✓ Approve selected requests"
    
    def deny_requests(self, request, queryset):
        """Bulk deny material requests"""
        updated = queryset.filter(status='Pending').update(
            status='Denied',
            remarks='Denied by admin'
        )
        self.message_user(request, f'{updated} request(s) denied.')
    deny_requests.short_description = "✗ Deny selected requests"
    
    def mark_completed(self, request, queryset):
        """Mark requests as completed"""
        updated = queryset.filter(status='Approved_Dep').update(
            status='Completed',
            approved_by=request.user.admin_profile if hasattr(request.user, 'admin_profile') else None,
            approved_date=timezone.now()
        )
        self.message_user(request, f'{updated} request(s) marked as completed.')
    mark_completed.short_description = "✓ Mark as completed"


# ==========================================
# MACHINE REQUEST CONFIGURATION
# ==========================================

@admin.register(MachineRequest)
class MachineRequestAdmin(admin.ModelAdmin):
    list_display = ['request_number', 'request_type', 'machine_type', 'urgency_badge', 'status_badge', 'requested_by', 'date_requested']
    list_filter = ['request_type', 'machine_type', 'urgency', 'status', 'date_requested']
    search_fields = ['request_number', 'machine_id', 'purpose']
    ordering = ['-date_requested']
    readonly_fields = ['request_number', 'date_requested', 'updated_at']
    
    fieldsets = (
        ('Request Information', {
            'fields': ('request_number', 'requested_by', 'request_type', 'machine_type', 'machine_id')
        }),
        ('Details', {
            'fields': ('purpose', 'urgency', 'estimated_cost')
        }),
        ('Status & Approval', {
            'fields': ('status', 'approved_by', 'approved_date', 'completion_date', 'remarks')
        }),
        ('Timestamps', {
            'fields': ('date_requested', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def urgency_badge(self, obj):
        colors = {
            'critical': '#e74c3c',
            'high': '#f39c12',
            'medium': '#3498db',
            'low': '#95a5a6',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.urgency, '#95a5a6'),
            obj.get_urgency_display()
        )
    urgency_badge.short_description = 'Urgency'
    
    def status_badge(self, obj):
        colors = {
            'pending': '#f39c12',
            'approved': '#3498db',
            'denied': '#e74c3c',
            'in_progress': '#16a085',
            'completed': '#27ae60',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, '#95a5a6'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    actions = ['approve_machine_requests', 'deny_machine_requests', 'mark_as_completed']
    
    def approve_machine_requests(self, request, queryset):
        updated = queryset.filter(status='pending').update(
            status='approved',
            approved_by=request.user.admin_profile if hasattr(request.user, 'admin_profile') else None,
            approved_date=timezone.now()
        )
        self.message_user(request, f'{updated} machine request(s) approved.')
    approve_machine_requests.short_description = "✓ Approve selected machine requests"
    
    def deny_machine_requests(self, request, queryset):
        updated = queryset.filter(status='pending').update(
            status='denied',
            remarks='Denied by admin'
        )
        self.message_user(request, f'{updated} machine request(s) denied.')
    deny_machine_requests.short_description = "✗ Deny selected machine requests"
    
    def mark_as_completed(self, request, queryset):
        updated = queryset.filter(status='approved').update(
            status='completed',
            completion_date=timezone.now()
        )
        self.message_user(request, f'{updated} machine request(s) marked as completed.')
    mark_as_completed.short_description = "✓ Mark as completed"


# ==========================================
# EMPLOYEE TASK CONFIGURATION
# ==========================================

@admin.register(EmployeeTask)
class EmployeeTaskAdmin(admin.ModelAdmin):
    list_display = ['task_number', 'assigned_to', 'priority_badge', 'status_badge', 'created_at']
    list_filter = ['priority', 'status', 'created_at']
    search_fields = ['task_number', 'task_description', 'assigned_to__employee_name']
    ordering = ['-created_at']
    readonly_fields = ['task_number', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Task Information', {
            'fields': ('task_number', 'assigned_to', 'task_description', 'priority')
        }),
        ('Status & Workflow', {
            'fields': ('status', 'workflow_notes', 'passed_to')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'started_at', 'completed_at', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Created By', {
            'fields': ('created_by',)
        }),
    )
    
    def priority_badge(self, obj):
        colors = {
            'high': '#e74c3c',
            'medium': '#f39c12',
            'low': '#3498db',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.priority, '#95a5a6'),
            obj.get_priority_display()
        )
    priority_badge.short_description = 'Priority'
    
    def status_badge(self, obj):
        colors = {
            'pending': '#f39c12',
            'in_progress': '#3498db',
            'completed': '#27ae60',
            'passed': '#16a085',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, '#95a5a6'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'


# ==========================================
# ACTIVITY LOG CONFIGURATION
# ==========================================

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user_display', 'action_badge', 'module_badge', 'description_short', 'ip_address']
    list_filter = ['action', 'module', 'timestamp']
    search_fields = ['user__username', 'description', 'ip_address']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'
    readonly_fields = ['timestamp', 'user', 'action', 'description', 'module', 'ip_address']
    
    fieldsets = (
        ('Activity Information', {
            'fields': ('user', 'action', 'module', 'description')
        }),
        ('Metadata', {
            'fields': ('ip_address', 'timestamp')
        }),
    )
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def user_display(self, obj):
        if obj.user:
            return obj.user.username
        return 'System'
    user_display.short_description = 'User'
    
    def action_badge(self, obj):
        colors = {
            'login': '#27ae60',
            'logout': '#95a5a6',
            'create': '#3498db',
            'update': '#16a085',
            'delete': '#e74c3c',
            'approve': '#27ae60',
            'deny': '#e74c3c',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-size: 0.8rem;">{}</span>',
            colors.get(obj.action, '#95a5a6'),
            obj.get_action_display()
        )
    action_badge.short_description = 'Action'
    
    def module_badge(self, obj):
        return format_html(
            '<span style="background-color: #34495e; color: white; padding: 3px 10px; border-radius: 3px; font-size: 0.8rem;">{}</span>',
            obj.get_module_display()
        )
    module_badge.short_description = 'Module'
    
    def description_short(self, obj):
        return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
    description_short.short_description = 'Description'


# ==========================================
# PROCUREMENT PLANNING CONFIGURATION
# ==========================================

@admin.register(ProcurementPlanning)
class ProcurementPlanningAdmin(admin.ModelAdmin):
    list_display = ['product', 'min_stock', 'suggested_procurement', 'last_updated']
    search_fields = ['product__item_name']
    readonly_fields = ['last_updated']
    ordering = ['product__item_name']


# ==========================================
# CONVERSION MODEL CONFIGURATION
# ==========================================

@admin.register(Conversion)
class ConversionAdmin(admin.ModelAdmin):
    list_display = ['product', 'roll_to_meter', 'roll_to_pc', 'roll_to_cone', 'roll_to_bundle', 'roll_to_box']
    search_fields = ['product__item_name']
    ordering = ['product__item_name']


# ==========================================
# SUPPLIER MODEL CONFIGURATION
# ==========================================

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['supplier_name', 'contact_person', 'email', 'phone', 'status_badge', 'total_pos', 'date_added']
    list_filter = ['is_active', 'date_added']
    search_fields = ['supplier_name', 'contact_person', 'email']
    ordering = ['supplier_name']
    readonly_fields = ['date_added', 'updated_at']
    
    fieldsets = (
        ('Supplier Information', {
            'fields': ('supplier_name', 'contact_person', 'email', 'phone', 'address')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('date_added', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="background-color: #27ae60; color: white; padding: 3px 10px; border-radius: 3px;">Active</span>'
            )
        return format_html(
            '<span style="background-color: #95a5a6; color: white; padding: 3px 10px; border-radius: 3px;">Inactive</span>'
        )
    status_badge.short_description = 'Status'
    
    def total_pos(self, obj):
        return obj.total_purchase_orders
    total_pos.short_description = 'Total POs'


# ==========================================
# PURCHASE ORDER CONFIGURATION
# ==========================================

class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1
    fields = ['product', 'quantity', 'unit_price', 'line_total']
    readonly_fields = ['line_total']


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'supplier', 'order_date', 'total_amount_display', 'status_badge', 'created_at']
    list_filter = ['status', 'order_date', 'supplier']
    search_fields = ['order_number', 'supplier__supplier_name']
    ordering = ['-order_date', '-created_at']
    date_hierarchy = 'order_date'
    inlines = [PurchaseOrderItemInline]
    readonly_fields = ['order_number', 'total_amount', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Purchase Order Information', {
            'fields': ('order_number', 'supplier', 'admin')
        }),
        ('Dates', {
            'fields': ('order_date', 'expected_delivery_date', 'actual_delivery_date')
        }),
        ('Status & Amount', {
            'fields': ('status', 'total_amount', 'remarks')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        colors = {
            'Draft': '#95a5a6',
            'Submitted': '#3498db',
            'Approved': '#27ae60',
            'Received': '#16a085',
            'Cancelled': '#e74c3c',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, '#95a5a6'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def total_amount_display(self, obj):
        return f"${obj.total_amount:,.2f}"
    total_amount_display.short_description = 'Total Amount'


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(admin.ModelAdmin):
    list_display = ['purchase_order', 'product', 'quantity', 'unit_price', 'line_total']
    list_filter = ['purchase_order__supplier']
    search_fields = ['purchase_order__order_number', 'product__item_name']
    
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'recipient', 'sender', 'notification_type_badge', 'is_read_badge', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['title', 'message', 'recipient__name', 'sender__name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'read_at']
    
    fieldsets = (
        ('Notification Information', {
            'fields': ('recipient', 'sender', 'notification_type', 'title', 'message', 'link')
        }),
        ('Status', {
            'fields': ('is_read', 'read_at')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def notification_type_badge(self, obj):
        colors = {
            'material_request': '#3498db',
            'machine_request': '#e67e22',
            'purchase_order': '#27ae60',
            'low_stock': '#e74c3c',
            'other': '#95a5a6',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.notification_type, '#95a5a6'),
            obj.get_notification_type_display()
        )
    notification_type_badge.short_description = 'Type'
    
    def is_read_badge(self, obj):
        if obj.is_read:
            return format_html(
                '<span style="color: #27ae60; font-weight: bold;"><i class="fas fa-check-circle"></i> Read</span>'
            )
        return format_html(
            '<span style="color: #e74c3c; font-weight: bold;"><i class="fas fa-circle"></i> Unread</span>'
        )
    is_read_badge.short_description = 'Status'
    
    def has_add_permission(self, request):
        return False


# Customize admin site header and title
admin.site.site_header = "🦂 LiongTrack Administration - Scorpions Team"
admin.site.site_title = "LiongTrack Admin Portal"
admin.site.index_title = "Welcome to LiongTrack Inventory Management System with RBAC"