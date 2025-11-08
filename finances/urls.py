"""
URL configuration for finances app.
"""

from django.urls import path
from . import views

app_name = 'finances'

urlpatterns = [
    path('', views.transaction_list, name='list'),
    path('create/', views.transaction_create, name='create'),
    path('<int:pk>/edit/', views.transaction_update, name='update'),
    path('<int:pk>/delete/', views.transaction_delete, name='delete'),
    path('budgets/', views.budget_list, name='budgets'),
]

