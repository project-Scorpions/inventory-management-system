"""
Complete URL Configuration for Inventory App
FINAL VERSION - With Notifications
"""

from django.urls import path
from . import views

urlpatterns = [
    # ==========================================
    # AUTHENTICATION URLS
    # ==========================================
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('employee/login/', views.employee_login_view, name='employee_login'),
    path('employee/logout/', views.employee_logout_view, name='employee_logout'),
    
    # ==========================================
    # DASHBOARD URLS
    # ==========================================
    path('', views.dashboard, name='dashboard'),
    path('employee/dashboard/', views.employee_dashboard, name='employee_dashboard'),
    
    # ==========================================
    # NOTIFICATION URLS (NEW)
    # ==========================================
    path('notifications/', views.notification_list, name='notification_list'),
    path('notifications/<int:pk>/read/', views.notification_mark_read, name='notification_mark_read'),
    path('notifications/mark-all-read/', views.notification_mark_all_read, name='notification_mark_all_read'),
    path('api/notifications/unread-count/', views.get_unread_count, name='get_unread_count'),
    
    # ==========================================
    # PRODUCT URLS (INVENTORY ADMIN + SUPER ADMIN)
    # ==========================================
    path('products/', views.product_list, name='product_list'),
    path('products/create/', views.product_create, name='product_create'),
    path('products/<int:pk>/update/', views.product_update, name='product_update'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    
    # ==========================================
    # STOCK IN URLS (INVENTORY ADMIN + SUPER ADMIN)
    # ==========================================
    path('stock-in/', views.stock_in_list, name='stock_in_list'),
    path('stock-in/create/', views.stock_in_create, name='stock_in_create'),
    
    # ==========================================
    # STOCK OUT URLS (INVENTORY ADMIN + SUPER ADMIN)
    # ==========================================
    path('stock-out/', views.stock_out_list, name='stock_out_list'),
    path('stock-out/create/', views.stock_out_create, name='stock_out_create'),
    
    # ==========================================
    # INVENTORY BALANCE URLS (INVENTORY ADMIN + SUPER ADMIN)
    # ==========================================
    path('inventory-balance/', views.inventory_balance_list, name='inventory_balance_list'),
    path('inventory-balance/<int:pk>/update/', views.inventory_balance_update, name='inventory_balance_update'),
    
    # ==========================================
    # MATERIAL REQUEST URLS (UPDATED)
    # ==========================================
    path('requests/', views.request_list, name='request_list'),
    path('requests/create/', views.request_create, name='request_create'),
    path('requests/<int:pk>/', views.request_detail, name='request_detail'),
    path('requests/<int:pk>/approve/', views.request_approve, name='request_approve'),
    path('requests/<int:pk>/notify/', views.request_notify_super_admin, name='request_notify'),
    
    # ==========================================
    # MACHINE REQUEST URLS (UPDATED)
    # ==========================================
    path('machine-requests/', views.machine_request_list, name='machine_request_list'),
    path('machine-requests/create/', views.machine_request_create, name='machine_request_create'),
    path('machine-requests/<int:pk>/', views.machine_request_detail, name='machine_request_detail'),
    path('machine-requests/<int:pk>/approve/', views.machine_request_approve, name='machine_request_approve'),
    path('machine-requests/<int:pk>/notify/', views.machine_request_notify_super_admin, name='machine_request_notify'),
    
    # ==========================================
    # EMPLOYEE TASK URLS
    # ==========================================
    path('tasks/', views.employee_task_list, name='employee_task_list'),
    path('tasks/create/', views.employee_task_create, name='employee_task_create'),
    path('tasks/<int:pk>/', views.employee_task_detail, name='employee_task_detail'),
    path('employee/tasks/<int:pk>/', views.employee_task_detail_employee, name='employee_task_detail_employee'),
    path('employee/tasks/<int:pk>/update/', views.employee_task_update, name='employee_task_update'),
    
    # ==========================================
    # EMPLOYEE URLS
    # ==========================================
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/create/', views.employee_create, name='employee_create'),
    path('employees/<int:pk>/update/', views.employee_update, name='employee_update'),
    path('employees/<int:pk>/', views.employee_detail, name='employee_detail'),
    
    # ==========================================
    # ACTIVITY LOG URLS (SUPER ADMIN ONLY)
    # ==========================================
    path('activity-logs/', views.activity_log_list, name='activity_log_list'),
    
    # ==========================================
    # SUPPLIER URLS (INVENTORY ADMIN + SUPER ADMIN)
    # ==========================================
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('suppliers/create/', views.supplier_create, name='supplier_create'),
    path('suppliers/<int:pk>/', views.supplier_detail, name='supplier_detail'),
    path('suppliers/<int:pk>/update/', views.supplier_update, name='supplier_update'),
    path('suppliers/<int:pk>/delete/', views.supplier_delete, name='supplier_delete'),
    
    # ==========================================
    # PURCHASE ORDER URLS (INVENTORY ADMIN + SUPER ADMIN)
    # ==========================================
    path('purchase-orders/', views.purchase_order_list, name='purchase_order_list'),
    path('purchase-orders/create/', views.purchase_order_create, name='purchase_order_create'),
    path('purchase-orders/<int:pk>/', views.purchase_order_detail, name='purchase_order_detail'),
    path('purchase-orders/<int:pk>/update/', views.purchase_order_update, name='purchase_order_update'),
    path('purchase-orders/<int:pk>/approve/', views.purchase_order_approve, name='purchase_order_approve'),
    path('purchase-orders/<int:pk>/receive/', views.purchase_order_receive, name='purchase_order_receive'),
    path('purchase-orders/<int:pk>/cancel/', views.purchase_order_cancel, name='purchase_order_cancel'),
    path('purchase-orders/<int:pk>/delete/', views.purchase_order_delete, name='purchase_order_delete'),
    
    # ==========================================
    # REPORTS URLS
    # ==========================================
    path('reports/', views.reports_view, name='reports'),
]