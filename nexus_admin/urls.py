"""
URL configuration for nexus_admin app.
"""

from django.urls import path
from . import views

app_name = 'nexus_admin'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('users/', views.user_list, name='user_list'),
    path('users/<int:pk>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:pk>/block/', views.user_block, name='user_block'),
    path('models/<str:app_label>/<str:model_name>/', views.model_list, name='model_list'),
    path('models/<str:app_label>/<str:model_name>/export/<str:format>/', views.model_export, name='model_export'),
    path('logs/', views.logs_view, name='logs'),
    path('health/', views.health_check, name='health'),
]

