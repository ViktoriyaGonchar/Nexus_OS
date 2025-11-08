"""
IP filtering middleware for admin panel.
"""

from django.conf import settings
from django.http import HttpResponseForbidden
from django.utils.deprecation import MiddlewareMixin


class IPFilterMiddleware(MiddlewareMixin):
    """
    Middleware to filter IP addresses for admin panel access.
    """
    
    def process_request(self, request):
        # Only apply to admin panel routes
        if not request.path.startswith('/admin-panel/'):
            return None
        
        # Get allowed IPs from settings
        allowed_ips = getattr(settings, 'ADMIN_ALLOWED_IPS', [])
        
        # If no IPs configured, allow all
        if not allowed_ips:
            return None
        
        # Get client IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        
        # Check if IP is allowed
        if ip not in allowed_ips:
            return HttpResponseForbidden('Access denied: IP address not allowed')
        
        return None

