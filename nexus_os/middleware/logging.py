"""
Logging middleware for tracking user actions.
"""

import logging
import json
from django.utils import timezone
from django.contrib.auth.models import AnonymousUser

logger = logging.getLogger('nexus_os')


class LoggingMiddleware:
    """
    Middleware to log all requests with user, IP, and operation details.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Get client IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR', 'unknown')
        
        # Get user info
        user = request.user if hasattr(request, 'user') else AnonymousUser()
        username = user.username if user.is_authenticated else 'anonymous'
        
        # Log request
        log_data = {
            'timestamp': timezone.now().isoformat(),
            'method': request.method,
            'path': request.path,
            'user': username,
            'ip_address': ip,
            'user_agent': request.META.get('HTTP_USER_AGENT', 'unknown'),
        }
        
        logger.info(f"Request: {request.method} {request.path}", extra=log_data)
        
        response = self.get_response(request)
        
        # Log response status
        log_data['status_code'] = response.status_code
        logger.info(f"Response: {response.status_code} for {request.method} {request.path}", extra=log_data)
        
        return response

