"""
URL configuration for files app.
"""

from django.urls import path
from . import views

app_name = 'files'

urlpatterns = [
    path('', views.file_list, name='list'),
    path('upload/', views.file_upload, name='upload'),
    path('<int:pk>/download/', views.file_download, name='download'),
    path('<int:pk>/delete/', views.file_delete, name='delete'),
]

