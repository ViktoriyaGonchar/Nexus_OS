"""
Financial management views for NexusOS.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from decimal import Decimal
import logging

from .models import Transaction, TransactionCategory, Budget

logger = logging.getLogger('finances')


@login_required
def transaction_list(request):
    """List all transactions."""
    transactions = Transaction.objects.filter(created_by=request.user)
    
    # Filtering
    type_filter = request.GET.get('type')
    category_id = request.GET.get('category')
    search = request.GET.get('search')
    
    if type_filter:
        transactions = transactions.filter(type=type_filter)
    if category_id:
        transactions = transactions.filter(category_id=category_id)
    if search:
        transactions = transactions.filter(Q(title__icontains=search) | Q(description__icontains=search))
    
    # Calculate totals
    income_total = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')
    expense_total = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')
    balance = income_total - expense_total
    
    # Pagination
    paginator = Paginator(transactions, 20)
    page = request.GET.get('page')
    transactions = paginator.get_page(page)
    
    categories = TransactionCategory.objects.all()
    
    context = {
        'transactions': transactions,
        'categories': categories,
        'type_filter': type_filter,
        'category_filter': category_id,
        'search_query': search,
        'income_total': income_total,
        'expense_total': expense_total,
        'balance': balance,
    }
    
    return render(request, 'finances/list.html', context)


@login_required
def transaction_create(request):
    """Create new transaction."""
    if request.method == 'POST':
        transaction = Transaction.objects.create(
            title=request.POST.get('title'),
            description=request.POST.get('description', ''),
            amount=Decimal(request.POST.get('amount', '0')),
            type=request.POST.get('type'),
            category_id=request.POST.get('category') or None,
            created_by=request.user,
            transaction_date=request.POST.get('transaction_date'),
        )
        messages.success(request, 'Transaction created successfully.')
        logger.info(f"Transaction created: {transaction.id}", extra={
            'user': request.user.username,
            'action': 'create_transaction',
            'transaction_id': transaction.id
        })
        return redirect('finances:list')
    
    categories = TransactionCategory.objects.all()
    context = {'categories': categories}
    return render(request, 'finances/transaction_form.html', context)


@login_required
def transaction_update(request, pk):
    """Update transaction."""
    transaction = get_object_or_404(Transaction, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        transaction.title = request.POST.get('title')
        transaction.description = request.POST.get('description', '')
        transaction.amount = Decimal(request.POST.get('amount', '0'))
        transaction.type = request.POST.get('type')
        transaction.category_id = request.POST.get('category') or None
        transaction.transaction_date = request.POST.get('transaction_date')
        transaction.save()
        
        messages.success(request, 'Transaction updated successfully.')
        logger.info(f"Transaction updated: {transaction.id}", extra={
            'user': request.user.username,
            'action': 'update_transaction',
            'transaction_id': transaction.id
        })
        return redirect('finances:list')
    
    categories = TransactionCategory.objects.all()
    context = {'transaction': transaction, 'categories': categories}
    return render(request, 'finances/transaction_form.html', context)


@login_required
def transaction_delete(request, pk):
    """Delete transaction."""
    transaction = get_object_or_404(Transaction, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        transaction_id = transaction.id
        transaction.delete()
        messages.success(request, 'Transaction deleted successfully.')
        logger.info(f"Transaction deleted: {transaction_id}", extra={
            'user': request.user.username,
            'action': 'delete_transaction',
            'transaction_id': transaction_id
        })
        return redirect('finances:list')
    
    context = {'transaction': transaction}
    return render(request, 'finances/delete.html', context)


@login_required
def budget_list(request):
    """List all budgets."""
    budgets = Budget.objects.filter(created_by=request.user)
    context = {'budgets': budgets}
    return render(request, 'finances/budgets.html', context)
