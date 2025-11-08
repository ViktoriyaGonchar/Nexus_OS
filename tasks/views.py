"""
Task management views for NexusOS.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
import logging

from .models import Task, TaskComment

logger = logging.getLogger('tasks')


@login_required
def task_list(request):
    """List all tasks."""
    tasks = Task.objects.all()
    
    # Filtering
    status = request.GET.get('status')
    priority = request.GET.get('priority')
    search = request.GET.get('search')
    
    if status:
        tasks = tasks.filter(status=status)
    if priority:
        tasks = tasks.filter(priority=priority)
    if search:
        tasks = tasks.filter(Q(title__icontains=search) | Q(description__icontains=search))
    
    # Pagination
    paginator = Paginator(tasks, 20)
    page = request.GET.get('page')
    tasks = paginator.get_page(page)
    
    context = {
        'tasks': tasks,
        'status_filter': status,
        'priority_filter': priority,
        'search_query': search,
    }
    
    return render(request, 'tasks/list.html', context)


@login_required
def task_detail(request, pk):
    """Task detail view."""
    task = get_object_or_404(Task, pk=pk)
    comments = task.comments.all()
    
    if request.method == 'POST':
        # Add comment
        content = request.POST.get('content')
        if content:
            TaskComment.objects.create(
                task=task,
                author=request.user,
                content=content
            )
            messages.success(request, 'Comment added successfully.')
            logger.info(f"Comment added to task {task.id}", extra={
                'user': request.user.username,
                'action': 'add_comment',
                'task_id': task.id
            })
            return redirect('tasks:detail', pk=pk)
    
    context = {
        'task': task,
        'comments': comments,
    }
    
    return render(request, 'tasks/detail.html', context)


@login_required
def task_create(request):
    """Create new task."""
    from profiles.models import User
    
    if request.method == 'POST':
        task = Task.objects.create(
            title=request.POST.get('title'),
            description=request.POST.get('description', ''),
            creator=request.user,
            assignee_id=request.POST.get('assignee') or None,
            priority=request.POST.get('priority', 'medium'),
            status=request.POST.get('status', 'todo'),
            due_date=request.POST.get('due_date') or None,
            tags=request.POST.get('tags', ''),
        )
        messages.success(request, 'Task created successfully.')
        logger.info(f"Task created: {task.id}", extra={
            'user': request.user.username,
            'action': 'create_task',
            'task_id': task.id
        })
        return redirect('tasks:detail', pk=task.pk)
    
    users = User.objects.filter(is_active=True)
    context = {'users': users}
    return render(request, 'tasks/form.html', context)


@login_required
def task_update(request, pk):
    """Update task."""
    task = get_object_or_404(Task, pk=pk)
    from profiles.models import User
    
    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description', '')
        task.assignee_id = request.POST.get('assignee') or None
        task.priority = request.POST.get('priority')
        task.status = request.POST.get('status')
        task.due_date = request.POST.get('due_date') or None
        task.tags = request.POST.get('tags', '')
        task.save()
        
        messages.success(request, 'Task updated successfully.')
        logger.info(f"Task updated: {task.id}", extra={
            'user': request.user.username,
            'action': 'update_task',
            'task_id': task.id
        })
        return redirect('tasks:detail', pk=task.pk)
    
    users = User.objects.filter(is_active=True)
    context = {'task': task, 'users': users}
    return render(request, 'tasks/form.html', context)


@login_required
def task_delete(request, pk):
    """Delete task."""
    task = get_object_or_404(Task, pk=pk)
    
    if request.method == 'POST':
        task_id = task.id
        task.delete()
        messages.success(request, 'Task deleted successfully.')
        logger.info(f"Task deleted: {task_id}", extra={
            'user': request.user.username,
            'action': 'delete_task',
            'task_id': task_id
        })
        return redirect('tasks:list')
    
    context = {'task': task}
    return render(request, 'tasks/delete.html', context)
