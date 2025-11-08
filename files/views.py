"""
File management views for NexusOS.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.db.models import Q
import logging
import os

from .models import File, FileCategory

logger = logging.getLogger('files')


@login_required
def file_list(request):
    """List all files."""
    files = File.objects.filter(uploaded_by=request.user)
    
    # Filtering
    category_id = request.GET.get('category')
    file_type = request.GET.get('file_type')
    search = request.GET.get('search')
    
    if category_id:
        files = files.filter(category_id=category_id)
    if file_type:
        files = files.filter(file_type=file_type)
    if search:
        files = files.filter(Q(name__icontains=search) | Q(description__icontains=search))
    
    # Pagination
    paginator = Paginator(files, 20)
    page = request.GET.get('page')
    files = paginator.get_page(page)
    
    categories = FileCategory.objects.all()
    
    context = {
        'files': files,
        'categories': categories,
        'category_filter': category_id,
        'file_type_filter': file_type,
        'search_query': search,
    }
    
    return render(request, 'files/list.html', context)


@login_required
def file_upload(request):
    """Upload new file."""
    if request.method == 'POST':
        uploaded_file = request.FILES.get('file')
        if uploaded_file:
            file_obj = File.objects.create(
                name=request.POST.get('name') or uploaded_file.name,
                original_filename=uploaded_file.name,
                file=uploaded_file,
                category_id=request.POST.get('category') or None,
                uploaded_by=request.user,
                description=request.POST.get('description', ''),
                tags=request.POST.get('tags', ''),
                is_public=request.POST.get('is_public') == 'on',
            )
            messages.success(request, 'File uploaded successfully.')
            logger.info(f"File uploaded: {file_obj.id}", extra={
                'user': request.user.username,
                'action': 'upload_file',
                'file_id': file_obj.id
            })
            return redirect('files:list')
        else:
            messages.error(request, 'Please select a file to upload.')
    
    categories = FileCategory.objects.all()
    context = {'categories': categories}
    return render(request, 'files/upload.html', context)


@login_required
def file_download(request, pk):
    """Download file."""
    file_obj = get_object_or_404(File, pk=pk)
    
    # Check permissions
    if file_obj.uploaded_by != request.user and not file_obj.is_public:
        raise Http404("File not found")
    
    # Increment download count
    file_obj.download_count += 1
    file_obj.save(update_fields=['download_count'])
    
    logger.info(f"File downloaded: {file_obj.id}", extra={
        'user': request.user.username,
        'action': 'download_file',
        'file_id': file_obj.id
    })
    
    return FileResponse(file_obj.file.open(), as_attachment=True, filename=file_obj.original_filename)


@login_required
def file_delete(request, pk):
    """Delete file."""
    file_obj = get_object_or_404(File, pk=pk, uploaded_by=request.user)
    
    if request.method == 'POST':
        file_id = file_obj.id
        file_obj.delete()
        messages.success(request, 'File deleted successfully.')
        logger.info(f"File deleted: {file_id}", extra={
            'user': request.user.username,
            'action': 'delete_file',
            'file_id': file_id
        })
        return redirect('files:list')
    
    context = {'file': file_obj}
    return render(request, 'files/delete.html', context)
