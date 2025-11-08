"""
Financial management models for NexusOS.
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from decimal import Decimal

User = get_user_model()


class TransactionCategory(models.Model):
    """
    Categories for financial transactions.
    """
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#28a745')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Transaction Category'
        verbose_name_plural = 'Transaction Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Transaction(models.Model):
    """
    Financial transaction model.
    """
    
    TYPE_CHOICES = [
        ('income', 'Income'),
        ('expense', 'Expense'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.ForeignKey(TransactionCategory, on_delete=models.SET_NULL, null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    transaction_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Transaction'
        verbose_name_plural = 'Transactions'
        ordering = ['-transaction_date', '-created_at']
        indexes = [
            models.Index(fields=['type', '-transaction_date']),
            models.Index(fields=['category', '-transaction_date']),
        ]
    
    def __str__(self):
        return f"{self.title} - ${self.amount}"


class Budget(models.Model):
    """
    Budget planning model.
    """
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    category = models.ForeignKey(TransactionCategory, on_delete=models.CASCADE, null=True, blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budgets')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Budget'
        verbose_name_plural = 'Budgets'
        ordering = ['-start_date']
    
    def __str__(self):
        return f"{self.name} - ${self.amount}"
    
    @property
    def spent_amount(self):
        """Calculate spent amount for this budget period."""
        expenses = Transaction.objects.filter(
            type='expense',
            transaction_date__gte=self.start_date,
            transaction_date__lte=self.end_date
        )
        if self.category:
            expenses = expenses.filter(category=self.category)
        return expenses.aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')
    
    @property
    def remaining_amount(self):
        """Calculate remaining budget."""
        return self.amount - self.spent_amount
