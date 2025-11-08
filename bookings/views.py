"""
Booking management views for NexusOS.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
import logging

from .models import Booking, Resource

logger = logging.getLogger('bookings')


@login_required
def booking_list(request):
    """List all bookings."""
    bookings = Booking.objects.filter(user=request.user)
    
    # Filtering
    status = request.GET.get('status')
    resource_id = request.GET.get('resource')
    search = request.GET.get('search')
    
    if status:
        bookings = bookings.filter(status=status)
    if resource_id:
        bookings = bookings.filter(resource_id=resource_id)
    if search:
        bookings = bookings.filter(Q(title__icontains=search) | Q(description__icontains=search))
    
    # Pagination
    paginator = Paginator(bookings, 20)
    page = request.GET.get('page')
    bookings = paginator.get_page(page)
    
    resources = Resource.objects.filter(is_active=True)
    
    context = {
        'bookings': bookings,
        'resources': resources,
        'status_filter': status,
        'resource_filter': resource_id,
        'search_query': search,
    }
    
    return render(request, 'bookings/list.html', context)


@login_required
def booking_create(request):
    """Create new booking."""
    if request.method == 'POST':
        booking = Booking.objects.create(
            resource_id=request.POST.get('resource'),
            user=request.user,
            title=request.POST.get('title'),
            description=request.POST.get('description', ''),
            start_time=request.POST.get('start_time'),
            end_time=request.POST.get('end_time'),
            status=request.POST.get('status', 'pending'),
        )
        messages.success(request, 'Booking created successfully.')
        logger.info(f"Booking created: {booking.id}", extra={
            'user': request.user.username,
            'action': 'create_booking',
            'booking_id': booking.id
        })
        return redirect('bookings:list')
    
    resources = Resource.objects.filter(is_active=True)
    context = {'resources': resources}
    return render(request, 'bookings/form.html', context)


@login_required
def booking_update(request, pk):
    """Update booking."""
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    
    if request.method == 'POST':
        booking.resource_id = request.POST.get('resource')
        booking.title = request.POST.get('title')
        booking.description = request.POST.get('description', '')
        booking.start_time = request.POST.get('start_time')
        booking.end_time = request.POST.get('end_time')
        booking.status = request.POST.get('status')
        booking.save()
        
        messages.success(request, 'Booking updated successfully.')
        logger.info(f"Booking updated: {booking.id}", extra={
            'user': request.user.username,
            'action': 'update_booking',
            'booking_id': booking.id
        })
        return redirect('bookings:list')
    
    resources = Resource.objects.filter(is_active=True)
    context = {'booking': booking, 'resources': resources}
    return render(request, 'bookings/form.html', context)


@login_required
def booking_delete(request, pk):
    """Delete booking."""
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    
    if request.method == 'POST':
        booking_id = booking.id
        booking.delete()
        messages.success(request, 'Booking deleted successfully.')
        logger.info(f"Booking deleted: {booking_id}", extra={
            'user': request.user.username,
            'action': 'delete_booking',
            'booking_id': booking_id
        })
        return redirect('bookings:list')
    
    context = {'booking': booking}
    return render(request, 'bookings/delete.html', context)
