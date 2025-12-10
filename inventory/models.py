"""
Complete Inventory Management System Models
With RBAC, Machine Requests, and Activity Logs
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db.models import Sum, F
from decimal import Decimal
from django.utils import timezone


# ==========================================
# ADMIN AND USER MANAGEMENT WITH RBAC
# ==========================================

class Admin(models.Model):
    """Admin users with different roles"""
    ROLE_CHOICES = [
        ('super_admin', 'Super Admin'),
        ('department_admin', 'Department Admin'),
        ('inventory_admin', 'Inventory Admin'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES)
    department = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'admins'
        verbose_name = 'Admin'
        verbose_name_plural = 'Admins'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.get_role_display()})"
    
    def can_manage_inventory(self):
        return self.role in ['super_admin', 'inventory_admin']
    
    def can_manage_department(self):
        return self.role in ['super_admin', 'department_admin']
    
    def can_approve_requests(self):
        return self.role in ['super_admin', 'inventory_admin']
    
    def can_view_all_logs(self):
        return self.role == 'super_admin'


# ==========================================
# EMPLOYEE MANAGEMENT
# ==========================================

class Employee(models.Model):
    """Department employees (tailors, sewers, etc.)"""
    EMPLOYEE_TYPE_CHOICES = [
        ('tailor', 'Tailor'),
        ('sewer', 'Sewer'),
        ('cutter', 'Cutter'),
        ('quality_control', 'Quality Control'),
        ('packer', 'Packer'),
        ('other', 'Other'),
    ]
    
    admin = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='employees')
    employee_name = models.CharField(max_length=100)
    staff_id = models.CharField(max_length=4, unique=True, help_text="4-digit staff ID for login")
    position = models.CharField(max_length=50, choices=EMPLOYEE_TYPE_CHOICES, default='other')
    department = models.CharField(max_length=50, blank=True, null=True)
    
    # Contact Information
    email = models.EmailField(max_length=100, blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    
    # Emergency Contact
    emergency_contact_name = models.CharField(max_length=100, blank=True, null=True)
    emergency_contact_number = models.CharField(max_length=15, blank=True, null=True)
    emergency_contact_relationship = models.CharField(max_length=50, blank=True, null=True)
    
    # Employment Details
    date_hired = models.DateField(null=True, blank=True)
    employment_status = models.CharField(max_length=20, choices=[
        ('regular', 'Regular'),
        ('probationary', 'Probationary'),
        ('contractual', 'Contractual'),
        ('part_time', 'Part Time'),
    ], default='regular', blank=True, null=True)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Skills and Notes
    skills = models.TextField(blank=True, null=True, help_text="List employee skills/specializations")
    notes = models.TextField(blank=True, null=True)
    
    date_added = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_senior_pwd = models.BooleanField(default=False, verbose_name="Senior/PWD")
    
    class Meta:
        db_table = 'employee'
        verbose_name = 'Employee'
        verbose_name_plural = 'Employees'
        ordering = ['-date_added']
    
    def __str__(self):
        return f"{self.employee_name} ({self.staff_id}) - {self.department}"
    
    @property
    def total_requests(self):
        return self.requests.count()
    
    @property
    def pending_requests(self):
        return self.requests.filter(status='Pending').count()
    
    @property
    def current_tasks(self):
        return self.tasks.filter(status__in=['pending', 'in_progress']).count()


# ==========================================
# PRODUCT MANAGEMENT
# ==========================================

class Product(models.Model):
    """Products/Items in inventory"""
    item_name = models.CharField(max_length=100, unique=True)
    unit = models.CharField(max_length=20)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'products'
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        ordering = ['item_name']
    
    def __str__(self):
        return f"{self.item_name} ({self.unit})"
    
    @property
    def current_stock(self):
        """Calculate current stock from inventory balance"""
        try:
            balance = self.inventory_balance
            return balance.quantity_unit
        except:
            return 0
    
    @property
    def total_stock_in(self):
        """Total stock received"""
        return self.stock_ins.aggregate(total=Sum('quantity'))['total'] or 0
    
    @property
    def total_stock_out(self):
        """Total stock issued"""
        return self.stock_outs.aggregate(total=Sum('quantity'))['total'] or 0


# ==========================================
# STOCK MANAGEMENT
# ==========================================

class StockIn(models.Model):
    """Stock received/incoming inventory"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_ins')
    admin = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='stock_ins')
    unit = models.CharField(max_length=20)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    quantity_meters = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity_klg = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date_in = models.DateField()
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'stock_in'
        verbose_name = 'Stock In'
        verbose_name_plural = 'Stock Ins'
        ordering = ['-date_in', '-created_at']
    
    def __str__(self):
        return f"Stock In: {self.product.item_name} - {self.quantity} {self.unit}"
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self.update_inventory_balance()
            # Log activity
            ActivityLog.objects.create(
                user=self.admin.user,
                action='stock_in',
                description=f"Added stock in: {self.product.item_name} - {self.quantity} {self.unit}",
                module='inventory'
            )
    
    def update_inventory_balance(self):
        """Update inventory balance when stock in is added"""
        balance, created = InventoryBalance.objects.get_or_create(
            product=self.product,
            defaults={'unit': self.unit}
        )
        balance.quantity_unit += self.quantity
        balance.quantity_meters += self.quantity_meters
        balance.quantity_klg += self.quantity_klg
        balance.save()


class StockOut(models.Model):
    """Stock issued/outgoing inventory"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_outs')
    admin = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='stock_outs')
    unit = models.CharField(max_length=20)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    quantity_meters = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity_klg = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date_out = models.DateField()
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'stock_out'
        verbose_name = 'Stock Out'
        verbose_name_plural = 'Stock Outs'
        ordering = ['-date_out', '-created_at']
    
    def __str__(self):
        return f"Stock Out: {self.product.item_name} - {self.quantity} {self.unit}"
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self.update_inventory_balance()
            # Log activity
            ActivityLog.objects.create(
                user=self.admin.user,
                action='stock_out',
                description=f"Stock out: {self.product.item_name} - {self.quantity} {self.unit}",
                module='inventory'
            )
    
    def update_inventory_balance(self):
        """Update inventory balance when stock out is added"""
        try:
            balance = InventoryBalance.objects.get(product=self.product)
            balance.quantity_unit -= self.quantity
            balance.quantity_meters -= self.quantity_meters
            balance.quantity_klg -= self.quantity_klg
            balance.save()
        except InventoryBalance.DoesNotExist:
            pass


class InventoryBalance(models.Model):
    """Current inventory balance for each product"""
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory_balance')
    unit = models.CharField(max_length=20)
    opening_inventory = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity_unit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity_meters = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity_klg = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    min_stock = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    procurement_suggestion = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'inventory_balance'
        verbose_name = 'Inventory Balance'
        verbose_name_plural = 'Inventory Balances'
        ordering = ['product__item_name']
    
    def __str__(self):
        return f"{self.product.item_name} - Balance: {self.quantity_unit} {self.unit}"
    
    @property
    def is_low_stock(self):
        """Check if stock is below minimum"""
        return self.quantity_unit < self.min_stock
    
    @property
    def is_out_of_stock(self):
        """Check if out of stock"""
        return self.quantity_unit <= 0
    
    @property
    def stock_status(self):
        """Return stock status"""
        if self.is_out_of_stock:
            return 'Out of Stock'
        elif self.is_low_stock:
            return 'Low Stock'
        else:
            return 'In Stock'


# ==========================================
# MATERIAL REQUEST MANAGEMENT
# ==========================================

class Request(models.Model):
    """Employee material/product requisition requests"""
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved_Dep', 'Approved by Department'),
        ('Denied', 'Denied'),
        ('Forwarded_Inv', 'Forwarded to Inventory'),
        ('Completed', 'Completed'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='requests')
    admin_dep = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='department_requests')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='requests')
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    purpose = models.CharField(max_length=255, blank=True, null=True)
    date_requested = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    remarks = models.TextField(blank=True, null=True)
    approved_by = models.ForeignKey(Admin, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_requests')
    approved_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'request'
        verbose_name = 'Material Request'
        verbose_name_plural = 'Material Requests'
        ordering = ['-date_requested']
    
    def __str__(self):
        return f"REQ-{self.pk:05d} - {self.product.item_name} by {self.employee.employee_name}"
    
    @property
    def request_number(self):
        return f"REQ-{self.pk:05d}"
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            # Log activity
            ActivityLog.objects.create(
                user=self.admin_dep.user,
                action='request_create',
                description=f"New material request: {self.request_number} - {self.product.item_name}",
                module='requisition'
            )


# ==========================================
# MACHINE REQUEST MANAGEMENT (NEW)
# ==========================================

class MachineRequest(models.Model):
    """Machine-related requests (purchase, repair, maintenance)"""
    REQUEST_TYPE_CHOICES = [
        ('new_machine', 'New Machine Purchase'),
        ('repair', 'Machine Repair'),
        ('maintenance', 'Machine Maintenance'),
        ('replacement_part', 'Replacement Part'),
    ]
    
    MACHINE_TYPE_CHOICES = [
        ('sewing_machine', 'Sewing Machine'),
        ('cutting_machine', 'Cutting Machine'),
        ('overlock_machine', 'Overlock Machine'),
        ('pressing_machine', 'Pressing Machine'),
        ('embroidery_machine', 'Embroidery Machine'),
        ('other', 'Other'),
    ]
    
    URGENCY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('denied', 'Denied'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    
    request_number = models.CharField(max_length=50, unique=True, blank=True)
    requested_by = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='machine_requests')
    request_type = models.CharField(max_length=50, choices=REQUEST_TYPE_CHOICES)
    machine_type = models.CharField(max_length=50, choices=MACHINE_TYPE_CHOICES)
    machine_id = models.CharField(max_length=100, blank=True, null=True, help_text="Existing machine ID (for repair/maintenance)")
    purpose = models.TextField(help_text="Explain the purpose or problem")
    urgency = models.CharField(max_length=20, choices=URGENCY_CHOICES, default='medium')
    estimated_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(Admin, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_machine_requests')
    approved_date = models.DateTimeField(null=True, blank=True)
    completion_date = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(blank=True, null=True)
    date_requested = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'machine_requests'
        verbose_name = 'Machine Request'
        verbose_name_plural = 'Machine Requests'
        ordering = ['-date_requested']
    
    def __str__(self):
        return f"{self.request_number} - {self.get_request_type_display()}"
    
    def save(self, *args, **kwargs):
        if not self.request_number:
            # Generate request number
            from datetime import datetime
            year = datetime.now().year
            last_request = MachineRequest.objects.filter(
                request_number__startswith=f'MCH-{year}'
            ).order_by('-request_number').first()
            
            if last_request and last_request.request_number:
                try:
                    last_num = int(last_request.request_number.split('-')[-1])
                    self.request_number = f"MCH-{year}-{last_num + 1:05d}"
                except:
                    self.request_number = f"MCH-{year}-00001"
            else:
                self.request_number = f"MCH-{year}-00001"
        
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            # Log activity
            ActivityLog.objects.create(
                user=self.requested_by.user,
                action='machine_request_create',
                description=f"New machine request: {self.request_number} - {self.get_request_type_display()}",
                module='machine_request'
            )


# ==========================================
# EMPLOYEE TASK WORKFLOW (NEW)
# ==========================================

class EmployeeTask(models.Model):
    """Tasks assigned to employees with workflow tracking"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('passed', 'Passed to Next'),
    ]
    
    task_number = models.CharField(max_length=50, unique=True, blank=True)
    assigned_to = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='tasks')
    task_description = models.TextField()
    priority = models.CharField(max_length=20, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')], default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    passed_to = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name='received_tasks')
    workflow_notes = models.TextField(blank=True, null=True, help_text="E.g., 'Sewing done, passed to cutter'")
    created_by = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='created_tasks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'employee_tasks'
        verbose_name = 'Employee Task'
        verbose_name_plural = 'Employee Tasks'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.task_number} - {self.assigned_to.employee_name}"
    
    def save(self, *args, **kwargs):
        if not self.task_number:
            # Generate task number
            from datetime import datetime
            year = datetime.now().year
            last_task = EmployeeTask.objects.filter(
                task_number__startswith=f'TASK-{year}'
            ).order_by('-task_number').first()
            
            if last_task and last_task.task_number:
                try:
                    last_num = int(last_task.task_number.split('-')[-1])
                    self.task_number = f"TASK-{year}-{last_num + 1:05d}"
                except:
                    self.task_number = f"TASK-{year}-00001"
            else:
                self.task_number = f"TASK-{year}-00001"
        
        super().save(*args, **kwargs)


# ==========================================
# ACTIVITY LOG (NEW)
# ==========================================

class ActivityLog(models.Model):
    """Centralized activity logging for all system actions"""
    MODULE_CHOICES = [
        ('inventory', 'Inventory'),
        ('requisition', 'Requisition'),
        ('machine_request', 'Machine Request'),
        ('employee', 'Employee'),
        ('task', 'Task'),
        ('account', 'Account Management'),
        ('auth', 'Authentication'),
        ('supplier', 'Supplier'),
        ('purchase_order', 'Purchase Order'),
    ]
    
    ACTION_CHOICES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('approve', 'Approve'),
        ('deny', 'Deny'),
        ('stock_in', 'Stock In'),
        ('stock_out', 'Stock Out'),
        ('request_create', 'Request Created'),
        ('request_approve', 'Request Approved'),
        ('machine_request_create', 'Machine Request Created'),
        ('task_update', 'Task Updated'),
        ('task_complete', 'Task Completed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='activity_logs')
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    description = models.TextField()
    module = models.CharField(max_length=50, choices=MODULE_CHOICES)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'activity_logs'
        verbose_name = 'Activity Log'
        verbose_name_plural = 'Activity Logs'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user.username if self.user else 'System'} - {self.get_action_display()} - {self.timestamp}"


# ==========================================
# PROCUREMENT PLANNING
# ==========================================

class ProcurementPlanning(models.Model):
    """Procurement planning for products"""
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='procurement_plan')
    min_stock = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    suggested_procurement = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'procurement_planning'
        verbose_name = 'Procurement Planning'
        verbose_name_plural = 'Procurement Planning'
    
    def __str__(self):
        return f"Procurement Plan: {self.product.item_name}"


# ==========================================
# CONVERSION RATES
# ==========================================

class Conversion(models.Model):
    """Unit conversion rates for products"""
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='conversion')
    roll_to_meter = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    roll_to_pc = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    roll_to_cone = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    roll_to_bundle = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    roll_to_box = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    
    class Meta:
        db_table = 'conversion'
        verbose_name = 'Conversion'
        verbose_name_plural = 'Conversions'
    
    def __str__(self):
        return f"Conversion rates for {self.product.item_name}"


# ==========================================
# SUPPLIER MANAGEMENT
# ==========================================

class Supplier(models.Model):
    """Suppliers for purchasing"""
    supplier_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    date_added = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'suppliers'
        verbose_name = 'Supplier'
        verbose_name_plural = 'Suppliers'
        ordering = ['supplier_name']
    
    def __str__(self):
        return self.supplier_name
    
    @property
    def total_purchase_orders(self):
        return self.purchase_orders.count()
    
    @property
    def total_amount_spent(self):
        return self.purchase_orders.aggregate(
            total=Sum('total_amount')
        )['total'] or 0


# ==========================================
# PURCHASE ORDER MANAGEMENT
# ==========================================

class PurchaseOrder(models.Model):
    """Purchase orders to suppliers"""
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Submitted', 'Submitted'),
        ('Approved', 'Approved'),
        ('Received', 'Received'),
        ('Cancelled', 'Cancelled'),
    ]
    
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='purchase_orders')
    admin = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='purchase_orders')
    order_number = models.CharField(max_length=50, unique=True, blank=True)
    order_date = models.DateField()
    expected_delivery_date = models.DateField(blank=True, null=True)
    actual_delivery_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Draft')
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'purchase_orders'
        verbose_name = 'Purchase Order'
        verbose_name_plural = 'Purchase Orders'
        ordering = ['-order_date', '-created_at']
    
    def __str__(self):
        return f"{self.order_number} - {self.supplier.supplier_name}"
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            # Generate order number
            from datetime import datetime
            year = datetime.now().year
            last_order = PurchaseOrder.objects.filter(
                order_number__startswith=f'PO-{year}'
            ).order_by('-order_number').first()
            
            if last_order and last_order.order_number:
                try:
                    last_num = int(last_order.order_number.split('-')[-1])
                    self.order_number = f"PO-{year}-{last_num + 1:06d}"
                except:
                    self.order_number = f"PO-{year}-000001"
            else:
                self.order_number = f"PO-{year}-000001"
        
        super().save(*args, **kwargs)
        # Calculate total amount
        self.calculate_total()
    
    def calculate_total(self):
        """Calculate total amount from order items"""
        total = self.items.aggregate(
            total=Sum(F('quantity') * F('unit_price'))
        )['total'] or 0
        
        if self.total_amount != total:
            self.total_amount = total
            PurchaseOrder.objects.filter(pk=self.pk).update(total_amount=total)
    
    def receive_order(self, admin):
        """Receive the purchase order and add to stock"""
        if self.status != 'Approved':
            return False, "Only approved orders can be received"
        
        from datetime import date
        for item in self.items.all():
            # Create stock in entry
            StockIn.objects.create(
                product=item.product,
                admin=admin,
                unit=item.product.unit,
                quantity=item.quantity,
                date_in=date.today(),
                remarks=f"From PO: {self.order_number}"
            )
        
        self.status = 'Received'
        self.actual_delivery_date = date.today()
        self.save()
        
        # Log activity
        ActivityLog.objects.create(
            user=admin.user,
            action='approve',
            description=f"Purchase order received: {self.order_number}",
            module='purchase_order'
        )
        
        return True, "Order received successfully"


class PurchaseOrderItem(models.Model):
    """Items in a purchase order"""
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='purchase_order_items')
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    class Meta:
        db_table = 'purchase_order_items'
        verbose_name = 'Purchase Order Item'
        verbose_name_plural = 'Purchase Order Items'
    
    def __str__(self):
        return f"{self.product.item_name} - {self.quantity}"
    
    def save(self, *args, **kwargs):
        # Calculate line total
        self.line_total = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        
        # Update purchase order total
        if self.purchase_order:
            self.purchase_order.calculate_total()
            
class Notification(models.Model):
    """Notification system for Super Admin"""
    NOTIFICATION_TYPES = [
        ('material_request', 'Material Request'),
        ('machine_request', 'Machine Request'),
        ('purchase_order', 'Purchase Order'),
        ('low_stock', 'Low Stock Alert'),
        ('other', 'Other'),
    ]
    
    recipient = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(Admin, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_notifications')
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=500, blank=True, null=True, help_text="URL to related item")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'notification'
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
    
    def __str__(self):
        return f"{self.title} - {self.recipient.name}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.read_at = timezone.now()
        self.save()
    
    @property
    def time_since(self):
        """Get time since notification was created"""
        from django.utils.timesince import timesince
        return timesince(self.created_at)