"""
Document management views for NexusOS.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
import logging

from .models import Document, DocumentCategory

logger = logging.getLogger('documents')


@login_required
def document_list(request):
    """List all documents."""
    documents = Document.objects.all()
    
    # Filtering
    status = request.GET.get('status')
    category_id = request.GET.get('category')
    search = request.GET.get('search')
    
    if status:
        documents = documents.filter(status=status)
    if category_id:
        documents = documents.filter(category_id=category_id)
    if search:
        documents = documents.filter(Q(title__icontains=search) | Q(content__icontains=search))
    
    # Pagination
    paginator = Paginator(documents, 20)
    page = request.GET.get('page')
    documents = paginator.get_page(page)
    
    categories = DocumentCategory.objects.all()
    
    context = {
        'documents': documents,
        'categories': categories,
        'status_filter': status,
        'category_filter': category_id,
        'search_query': search,
    }
    
    return render(request, 'documents/list.html', context)


@login_required
def document_detail(request, pk):
    """Document detail view."""
    document = get_object_or_404(Document, pk=pk)
    
    # Increment views count
    document.views_count += 1
    document.save(update_fields=['views_count'])
    
    context = {'document': document}
    return render(request, 'documents/detail.html', context)


@login_required
def document_create(request):
    """Create new document."""
    if request.method == 'POST':
        document = Document.objects.create(
            title=request.POST.get('title'),
            content=request.POST.get('content', ''),
            author=request.user,
            category_id=request.POST.get('category') or None,
            status=request.POST.get('status', 'draft'),
            tags=request.POST.get('tags', ''),
        )
        messages.success(request, 'Document created successfully.')
        logger.info(f"Document created: {document.id}", extra={
            'user': request.user.username,
            'action': 'create_document',
            'document_id': document.id
        })
        return redirect('documents:detail', pk=document.pk)
    
    categories = DocumentCategory.objects.all()
    context = {'categories': categories}
    return render(request, 'documents/form.html', context)


@login_required
def document_update(request, pk):
    """Update document."""
    document = get_object_or_404(Document, pk=pk)
    
    if request.method == 'POST':
        document.title = request.POST.get('title')
        document.content = request.POST.get('content', '')
        document.category_id = request.POST.get('category') or None
        document.status = request.POST.get('status')
        document.tags = request.POST.get('tags', '')
        document.version += 1
        document.save()
        
        messages.success(request, 'Document updated successfully.')
        logger.info(f"Document updated: {document.id}", extra={
            'user': request.user.username,
            'action': 'update_document',
            'document_id': document.id
        })
        return redirect('documents:detail', pk=document.pk)
    
    categories = DocumentCategory.objects.all()
    context = {'document': document, 'categories': categories}
    return render(request, 'documents/form.html', context)


@login_required
def document_delete(request, pk):
    """Delete document."""
    document = get_object_or_404(Document, pk=pk)
    
    if request.method == 'POST':
        document_id = document.id
        document.delete()
        messages.success(request, 'Document deleted successfully.')
        logger.info(f"Document deleted: {document_id}", extra={
            'user': request.user.username,
            'action': 'delete_document',
            'document_id': document_id
        })
        return redirect('documents:list')
    
    context = {'document': document}
    return render(request, 'documents/delete.html', context)
