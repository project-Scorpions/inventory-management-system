"""
Custom Middleware for Activity Logging
"""

from django.utils.deprecation import MiddlewareMixin
from .models import ActivityLog


class ActivityLogMiddleware(MiddlewareMixin):
    """Middleware to log user authentication activities"""
    
    def process_request(self, request):
        # Store IP address in request for later use
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        request.ip_address = ip
        return None
    
    def process_response(self, request, response):
        # Log login/logout activities
        if hasattr(request, 'user') and request.user.is_authenticated:
            path = request.path
            
            # Log login
            if path == '/login/' and request.method == 'POST' and response.status_code == 302:
                ActivityLog.objects.create(
                    user=request.user,
                    action='login',
                    description=f"User logged in from {getattr(request, 'ip_address', 'unknown')}",
                    module='auth',
                    ip_address=getattr(request, 'ip_address', None)
                )
            
            # Log logout
            elif path == '/logout/' and request.method in ['GET', 'POST']:
                ActivityLog.objects.create(
                    user=request.user,
                    action='logout',
                    description=f"User logged out",
                    module='auth',
                    ip_address=getattr(request, 'ip_address', None)
                )
        
        return response