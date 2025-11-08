"""
URL configuration for profiles app.
"""

from django.urls import path
from . import views

app_name = 'profiles'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('api/theme/', views.theme_toggle_view, name='theme_toggle'),
]

