# core/urls.py
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

# Import EVERYTHING from attendance.views
from apps.attendance.views import (
    AttendanceLogView, 
    AttendanceDashboardView, 
    EmployeeStatsView, 
    register_view
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/attendance/log/', AttendanceLogView.as_view()),
    
    # Auth
    path('login/', auth_views.LoginView.as_view(template_name='attendance/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', register_view, name='register'),

    # Dashboards
    path('', AttendanceDashboardView.as_view(), name='home'), 
    path('employee-stats/', EmployeeStatsView.as_view(), name='employee_stats'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)