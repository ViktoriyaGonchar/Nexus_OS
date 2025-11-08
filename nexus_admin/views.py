"""
Custom admin panel views for NexusOS.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from django.apps import apps
from django.conf import settings
import logging
import csv
import json
from io import BytesIO

try:
    from openpyxl import Workbook
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

logger = logging.getLogger('nexus_admin')


def check_admin_permission(user):
    """Check if user has admin permissions."""
    return user.is_authenticated and (user.is_superuser or user.is_superadmin() or user.is_moderator())


@login_required
def dashboard(request):
    """Admin dashboard."""
    if not check_admin_permission(request.user):
        messages.error(request, 'Access denied. Admin permissions required.')
        return redirect('dashboard')
    
    from profiles.models import User, UserActivity
    from tasks.models import Task
    from documents.models import Document
    from finances.models import Transaction
    
    # Statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    total_tasks = Task.objects.count()
    total_documents = Document.objects.count()
    total_transactions = Transaction.objects.count()
    
    # Recent activities
    recent_activities = UserActivity.objects.all().order_by('-created_at')[:10]
    
    context = {
        'total_users': total_users,
        'active_users': active_users,
        'total_tasks': total_tasks,
        'total_documents': total_documents,
        'total_transactions': total_transactions,
        'recent_activities': recent_activities,
    }
    
    return render(request, 'nexus_admin/dashboard.html', context)


@login_required
def user_list(request):
    """List all users."""
    if not check_admin_permission(request.user):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    from profiles.models import User
    
    users = User.objects.all()
    
    # Filtering
    role = request.GET.get('role')
    search = request.GET.get('search')
    is_active = request.GET.get('is_active')
    
    if role:
        users = users.filter(role=role)
    if search:
        users = users.filter(Q(username__icontains=search) | Q(email__icontains=search))
    if is_active is not None:
        users = users.filter(is_active=is_active == 'true')
    
    # Pagination
    paginator = Paginator(users, 20)
    page = request.GET.get('page')
    users = paginator.get_page(page)
    
    context = {
        'users': users,
        'role_filter': role,
        'search_query': search,
        'is_active_filter': is_active,
    }
    
    return render(request, 'nexus_admin/users/list.html', context)


@login_required
def user_edit(request, pk):
    """Edit user."""
    if not check_admin_permission(request.user):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    from profiles.models import User
    
    user = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.role = request.POST.get('role')
        user.is_active = request.POST.get('is_active') == 'on'
        if request.POST.get('password'):
            user.set_password(request.POST.get('password'))
        user.save()
        
        messages.success(request, 'User updated successfully.')
        logger.info(f"User updated: {user.id}", extra={
            'user': request.user.username,
            'action': 'update_user',
            'target_user_id': user.id
        })
        return redirect('nexus_admin:user_list')
    
    context = {'user': user}
    return render(request, 'nexus_admin/users/form.html', context)


@login_required
def user_block(request, pk):
    """Block/unblock user."""
    if not check_admin_permission(request.user):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    from profiles.models import User
    
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active
    user.save()
    
    action = 'unblocked' if user.is_active else 'blocked'
    messages.success(request, f'User {action} successfully.')
    logger.info(f"User {action}: {user.id}", extra={
        'user': request.user.username,
        'action': f'{action}_user',
        'target_user_id': user.id
    })
    
    return redirect('nexus_admin:user_list')


@login_required
def model_list(request, app_label, model_name):
    """Universal CRUD interface for any model."""
    if not check_admin_permission(request.user):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    try:
        model = apps.get_model(app_label, model_name)
    except LookupError:
        messages.error(request, 'Model not found.')
        return redirect('nexus_admin:dashboard')
    
    objects = model.objects.all()
    
    # Filtering
    search = request.GET.get('search')
    if search:
        # Try to search in common fields
        search_fields = ['name', 'title', 'username', 'email']
        q_objects = Q()
        for field in search_fields:
            if hasattr(model, field):
                q_objects |= Q(**{f'{field}__icontains': search})
        if q_objects:
            objects = objects.filter(q_objects)
    
    # Sorting
    sort = request.GET.get('sort')
    if sort:
        objects = objects.order_by(sort)
    else:
        objects = objects.order_by('-id')
    
    # Pagination
    paginator = Paginator(objects, 20)
    page = request.GET.get('page')
    objects = paginator.get_page(page)
    
    context = {
        'model': model,
        'model_name': model_name,
        'app_label': app_label,
        'objects': objects,
        'search_query': search,
        'sort_field': sort,
    }
    
    return render(request, 'nexus_admin/models/list.html', context)


@login_required
def model_export(request, app_label, model_name, format='csv'):
    """Export model data to CSV/XLSX."""
    if not check_admin_permission(request.user):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    try:
        model = apps.get_model(app_label, model_name)
    except LookupError:
        messages.error(request, 'Model not found.')
        return redirect('nexus_admin:dashboard')
    
    objects = model.objects.all()
    
    if format == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{model_name}.csv"'
        
        writer = csv.writer(response)
        
        # Write headers
        field_names = [f.name for f in model._meta.fields]
        writer.writerow(field_names)
        
        # Write data
        for obj in objects:
            row = [getattr(obj, field) for field in field_names]
            writer.writerow(row)
        
        logger.info(f"Model exported to CSV: {app_label}.{model_name}", extra={
            'user': request.user.username,
            'action': 'export_model',
            'model': f'{app_label}.{model_name}'
        })
        
        return response
    
    elif format == 'xlsx':
        if not HAS_OPENPYXL:
            messages.error(request, 'XLSX export requires openpyxl package. Please install it.')
            return redirect('nexus_admin:model_list', app_label=app_label, model_name=model_name)
        
        wb = Workbook()
        ws = wb.active
        ws.title = model_name
        
        # Write headers
        field_names = [f.name for f in model._meta.fields]
        ws.append(field_names)
        
        # Write data
        for obj in objects:
            row = [getattr(obj, field) for field in field_names]
            ws.append(row)
        
        # Save to BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{model_name}.xlsx"'
        
        logger.info(f"Model exported to XLSX: {app_label}.{model_name}", extra={
            'user': request.user.username,
            'action': 'export_model',
            'model': f'{app_label}.{model_name}'
        })
        
        return response
    
    messages.error(request, 'Invalid export format.')
    return redirect('nexus_admin:model_list', app_label=app_label, model_name=model_name)


@login_required
def logs_view(request):
    """View system logs."""
    if not check_admin_permission(request.user):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    import os
    from django.conf import settings
    
    log_file = settings.LOGGING_DIR / 'nexus_os.log'
    logs = []
    
    if log_file.exists():
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            # Get last 100 lines
            for line in lines[-100:]:
                try:
                    log_entry = json.loads(line.strip())
                    logs.append(log_entry)
                except:
                    pass
    
    # Filtering
    level = request.GET.get('level')
    user_filter = request.GET.get('user')
    
    if level:
        logs = [log for log in logs if log.get('levelname', '').lower() == level.lower()]
    if user_filter:
        logs = [log for log in logs if user_filter.lower() in log.get('user', '').lower()]
    
    # Reverse to show newest first
    logs.reverse()
    
    context = {
        'logs': logs[:50],  # Show last 50
        'level_filter': level,
        'user_filter': user_filter,
    }
    
    return render(request, 'nexus_admin/logs.html', context)


@login_required
def health_check(request):
    """System health check."""
    if not check_admin_permission(request.user):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    from django.db import connection
    from django.core.cache import cache
    
    # Database check
    db_status = 'ok'
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except:
        db_status = 'error'
    
    # Cache check
    cache_status = 'ok'
    try:
        cache.set('health_check', 'ok', 10)
        if cache.get('health_check') != 'ok':
            cache_status = 'error'
    except:
        cache_status = 'error'
    
    context = {
        'db_status': db_status,
        'cache_status': cache_status,
    }
    
    return render(request, 'nexus_admin/health.html', context)
