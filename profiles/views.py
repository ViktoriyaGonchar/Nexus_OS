"""
User profile views for NexusOS.
"""

from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
import logging

logger = logging.getLogger('nexus_os')


def login_view(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('profiles:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Special demo admin credentials
        if username == 'admin' and password == 'admin':
            from profiles.models import User
            try:
                user = User.objects.get(username='admin')
            except User.DoesNotExist:
                # Create admin user if doesn't exist
                user = User.objects.create_superuser(
                    username='admin',
                    email='admin@nexusos.local',
                    password='admin',
                    role='superadmin'
                )
            login(request, user)
            logger.info(f"Admin login: {username}", extra={
                'user': username,
                'ip_address': request.META.get('REMOTE_ADDR'),
                'action': 'login'
            })
            messages.success(request, 'Welcome back!')
            return redirect('profiles:dashboard')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            logger.info(f"User login: {username}", extra={
                'user': username,
                'ip_address': request.META.get('REMOTE_ADDR'),
                'action': 'login'
            })
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('profiles:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'profiles/login.html')


@login_required
def logout_view(request):
    """User logout view."""
    username = request.user.username
    logger.info(f"User logout: {username}", extra={
        'user': username,
        'ip_address': request.META.get('REMOTE_ADDR'),
        'action': 'logout'
    })
    from django.contrib.auth import logout
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('profiles:login')


@login_required
def dashboard_view(request):
    """Main dashboard view."""
    from tasks.models import Task
    from documents.models import Document
    from finances.models import Transaction
    from bookings.models import Booking
    
    # Get recent items for dashboard
    recent_tasks = Task.objects.filter(assignee=request.user).order_by('-created_at')[:5]
    recent_documents = Document.objects.filter(author=request.user).order_by('-created_at')[:5]
    recent_transactions = Transaction.objects.filter(created_by=request.user).order_by('-created_at')[:5]
    upcoming_bookings = Booking.objects.filter(user=request.user, status='confirmed').order_by('start_time')[:5]
    
    context = {
        'recent_tasks': recent_tasks,
        'recent_documents': recent_documents,
        'recent_transactions': recent_transactions,
        'upcoming_bookings': upcoming_bookings,
    }
    
    return render(request, 'profiles/dashboard.html', context)


@login_required
def profile_view(request):
    """User profile view."""
    return render(request, 'profiles/profile.html', {'user': request.user})


@require_http_methods(["POST"])
def theme_toggle_view(request):
    """Toggle theme preference."""
    theme = request.POST.get('theme', 'light')
    if theme in ['light', 'dark']:
        request.session['theme'] = theme
        return JsonResponse({'success': True, 'theme': theme})
    return JsonResponse({'success': False}, status=400)
