"""
Chat views for NexusOS.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
import logging

from .models import ChatRoom, Message

logger = logging.getLogger('chat')


@login_required
def room_list(request):
    """List all chat rooms for user."""
    rooms = ChatRoom.objects.filter(members=request.user)
    context = {'rooms': rooms}
    return render(request, 'chat/list.html', context)


@login_required
def room_detail(request, pk):
    """Chat room detail view."""
    room = get_object_or_404(ChatRoom, pk=pk, members=request.user)
    messages_list = room.messages.all().order_by('created_at')
    
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(
                room=room,
                author=request.user,
                content=content
            )
            logger.info(f"Message sent in room {room.id}", extra={
                'user': request.user.username,
                'action': 'send_message',
                'room_id': room.id
            })
            return redirect('chat:detail', pk=pk)
    
    # Pagination for messages
    paginator = Paginator(messages_list, 50)
    page = request.GET.get('page')
    messages_list = paginator.get_page(page)
    
    context = {
        'room': room,
        'messages': messages_list,
    }
    
    return render(request, 'chat/detail.html', context)


@login_required
def room_create(request):
    """Create new chat room."""
    from profiles.models import User
    
    if request.method == 'POST':
        room = ChatRoom.objects.create(
            name=request.POST.get('name'),
            description=request.POST.get('description', ''),
            room_type=request.POST.get('room_type', 'group'),
            created_by=request.user,
            is_private=request.POST.get('is_private') == 'on',
        )
        
        # Add creator as member
        room.members.add(request.user)
        
        # Add selected members
        member_ids = request.POST.getlist('members')
        if member_ids:
            members = User.objects.filter(id__in=member_ids)
            room.members.add(*members)
        
        messages.success(request, 'Chat room created successfully.')
        logger.info(f"Chat room created: {room.id}", extra={
            'user': request.user.username,
            'action': 'create_room',
            'room_id': room.id
        })
        return redirect('chat:detail', pk=room.pk)
    
    users = User.objects.filter(is_active=True).exclude(id=request.user.id)
    context = {'users': users}
    return render(request, 'chat/form.html', context)
