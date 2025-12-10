"""
Forms for Inventory Management System
FIXED: Task Update Form with Employee Position Display
"""

from django import forms
from django.contrib.auth.models import User
from django.forms import inlineformset_factory
from .models import (
    Product, StockIn, StockOut, Employee, Request, Conversion,
    Supplier, PurchaseOrder, PurchaseOrderItem, InventoryBalance,
    MachineRequest, EmployeeTask
)


# ==========================================
# AUTHENTICATION FORMS
# ==========================================

class LoginForm(forms.Form):
    """Admin login form"""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter username',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password'
        })
    )


class EmployeeLoginForm(forms.Form):
    """Simple employee login form (4-digit Staff ID only)"""
    staff_id = forms.CharField(
        max_length=4,
        min_length=4,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg text-center',
            'placeholder': '****',
            'maxlength': '4',
            'pattern': '[0-9]{4}',
            'inputmode': 'numeric',
            'style': 'font-size: 2rem; letter-spacing: 1rem;',
            'autofocus': True
        }),
        help_text='Enter your 4-digit Staff ID'
    )


# ==========================================
# PRODUCT FORMS
# ==========================================

class ProductForm(forms.ModelForm):
    """Form for creating and editing products"""
    class Meta:
        model = Product
        fields = ['item_name', 'unit', 'description']
        widgets = {
            'item_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),
            'unit': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., pcs, meters, kg, rolls'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Product description (optional)'
            }),
        }


# ==========================================
# STOCK MANAGEMENT FORMS
# ==========================================

class StockInForm(forms.ModelForm):
    """Form for recording stock in"""
    class Meta:
        model = StockIn
        fields = ['product', 'unit', 'quantity', 'quantity_meters', 'quantity_klg', 'date_in', 'remarks']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01'
            }),
            'quantity_meters': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'quantity_klg': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'date_in': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes (optional)'
            }),
        }


class StockOutForm(forms.ModelForm):
    """Form for recording stock out"""
    class Meta:
        model = StockOut
        fields = ['product', 'unit', 'quantity', 'quantity_meters', 'quantity_klg', 'date_out', 'remarks']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01'
            }),
            'quantity_meters': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'quantity_klg': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'date_out': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes (optional)'
            }),
        }


class InventoryBalanceForm(forms.ModelForm):
    """Form for updating inventory balance settings"""
    class Meta:
        model = InventoryBalance
        fields = ['min_stock', 'procurement_suggestion']
        widgets = {
            'min_stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'procurement_suggestion': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
        }


# ==========================================
# EMPLOYEE FORMS
# ==========================================

class EmployeeForm(forms.ModelForm):
    """Form for creating and editing employees"""
    class Meta:
        model = Employee
        fields = [
            'employee_name', 'staff_id', 'position', 'department',
            'email', 'phone_number', 'address',
            'emergency_contact_name', 'emergency_contact_number', 'emergency_contact_relationship',
            'date_hired', 'employment_status', 'daily_rate',
            'skills', 'notes', 'is_senior_pwd', 'is_active'
        ]
        widgets = {
            'employee_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Full name'
            }),
            'staff_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '4-digit Staff ID',
                'maxlength': '4',
                'pattern': '[0-9]{4}'
            }),
            'position': forms.Select(attrs={'class': 'form-control'}),
            'department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Department'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@example.com'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '09XX-XXX-XXXX'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Complete address'
            }),
            'emergency_contact_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Emergency contact name'
            }),
            'emergency_contact_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '09XX-XXX-XXXX'
            }),
            'emergency_contact_relationship': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Relationship (e.g., Mother, Spouse)'
            }),
            'date_hired': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'employment_status': forms.Select(attrs={'class': 'form-control'}),
            'daily_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'skills': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'List skills/specializations'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes'
            }),
            'is_senior_pwd': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


# ==========================================
# REQUEST/REQUISITION FORMS
# ==========================================

class RequestForm(forms.ModelForm):
    """Form for creating material requisition requests"""
    class Meta:
        model = Request
        fields = ['employee', 'product', 'quantity', 'purpose']
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-control'}),
            'product': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01'
            }),
            'purpose': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Purpose of request'
            }),
        }


# ==========================================
# MACHINE REQUEST FORMS
# ==========================================

class MachineRequestForm(forms.ModelForm):
    """Form for creating machine requests"""
    class Meta:
        model = MachineRequest
        fields = [
            'request_type', 'machine_type', 'machine_id', 
            'purpose', 'urgency', 'estimated_cost'
        ]
        widgets = {
            'request_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'machine_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'machine_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Machine ID (for repair/maintenance only)'
            }),
            'purpose': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Explain the purpose or describe the problem in detail...'
            }),
            'urgency': forms.Select(attrs={
                'class': 'form-control'
            }),
            'estimated_cost': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': 'Estimated cost (optional)'
            }),
        }


class MachineRequestApprovalForm(forms.ModelForm):
    """Form for approving/denying machine requests"""
    class Meta:
        model = MachineRequest
        fields = ['status', 'remarks']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Add remarks or notes...'
            }),
        }


# ==========================================
# EMPLOYEE TASK FORMS (FIXED)
# ==========================================

class EmployeeTaskForm(forms.ModelForm):
    """Form for creating employee tasks"""
    class Meta:
        model = EmployeeTask
        fields = ['assigned_to', 'task_description', 'priority']
        widgets = {
            'assigned_to': forms.Select(attrs={
                'class': 'form-control'
            }),
            'task_description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the task in detail...'
            }),
            'priority': forms.Select(attrs={
                'class': 'form-control'
            }),
        }


class TaskUpdateForm(forms.ModelForm):
    """Form for employees to update their tasks - FIXED with position display"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # FIXED: Show employee name with position in dropdown
        if 'passed_to' in self.fields:
            self.fields['passed_to'].queryset = Employee.objects.filter(
                is_active=True
            ).order_by('position', 'employee_name')
            
            # FIXED: Custom label showing name and position
            self.fields['passed_to'].label_from_instance = lambda obj: f"{obj.employee_name} ({obj.get_position_display()})"
    
    class Meta:
        model = EmployeeTask
        fields = ['status', 'workflow_notes', 'passed_to']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'workflow_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'E.g., "Sewing completed, ready for cutting"'
            }),
            'passed_to': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        help_texts = {
            'passed_to': 'Select the next employee based on their position in the workflow'
        }


# ==========================================
# CONVERSION FORMS
# ==========================================

class ConversionForm(forms.ModelForm):
    """Form for unit conversion rates"""
    class Meta:
        model = Conversion
        fields = ['product', 'roll_to_meter', 'roll_to_pc', 'roll_to_cone', 'roll_to_bundle', 'roll_to_box']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'roll_to_meter': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'placeholder': '0.000'
            }),
            'roll_to_pc': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'placeholder': '0.000'
            }),
            'roll_to_cone': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'placeholder': '0.000'
            }),
            'roll_to_bundle': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'placeholder': '0.000'
            }),
            'roll_to_box': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'placeholder': '0.000'
            }),
        }


# ==========================================
# SUPPLIER FORMS
# ==========================================

class SupplierForm(forms.ModelForm):
    """Form for creating and editing suppliers"""
    class Meta:
        model = Supplier
        fields = ['supplier_name', 'contact_person', 'email', 'phone', 'address', 'is_active']
        widgets = {
            'supplier_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Supplier company name'
            }),
            'contact_person': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Contact person name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'supplier@example.com'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+1234567890'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Full address'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }


# ==========================================
# PURCHASE ORDER FORMS
# ==========================================

class PurchaseOrderForm(forms.ModelForm):
    """Form for creating purchase orders"""
    class Meta:
        model = PurchaseOrder
        fields = ['supplier', 'order_date', 'expected_delivery_date', 'remarks']
        widgets = {
            'supplier': forms.Select(attrs={'class': 'form-control'}),
            'order_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'expected_delivery_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes (optional)'
            }),
        }


class PurchaseOrderItemForm(forms.ModelForm):
    """Form for purchase order items"""
    class Meta:
        model = PurchaseOrderItem
        fields = ['product', 'quantity', 'unit_price']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01',
                'placeholder': '0.00'
            }),
            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
        }


# Formset for multiple items in a purchase order
PurchaseOrderItemFormSet = inlineformset_factory(
    PurchaseOrder,
    PurchaseOrderItem,
    form=PurchaseOrderItemForm,
    extra=3,
    can_delete=True,
    min_num=1,
    validate_min=True
)