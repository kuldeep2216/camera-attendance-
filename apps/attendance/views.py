# apps/attendance/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, TemplateView
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import date, timedelta, time
from django.contrib.auth.models import User
from django.contrib import messages
from collections import defaultdict

from .models import AttendanceLog
from apps.employees.models import Employee
from apps.employees.forms import EmployeeRegistrationForm # Ensure this form exists
from services.attendance_logic import AttendanceService, AttendanceAnalytics

# 1. API for Camera
class AttendanceLogView(APIView):
    def post(self, request):
        emp_id_str = request.data.get('employee_id')
        conf = request.data.get('detection_confidence')
        snap = request.FILES.get('snapshot_image')
        try:
            employee = Employee.objects.get(employee_id=emp_id_str)
            entry_type = AttendanceService.determine_entry_type(employee)
            AttendanceLog.objects.create(
                employee=employee, timestamp=timezone.now(),
                entry_type=entry_type, detection_confidence=conf, snapshot_image=snap
            )
            return Response({"entry": entry_type}, status=status.HTTP_201_CREATED)
        except Employee.DoesNotExist:
            return Response({"error": "Unknown Employee"}, status=status.HTTP_404_NOT_FOUND)

# 2. Unified Dashboard (The Home Page)
class AttendanceDashboardView(LoginRequiredMixin, ListView):
    model = AttendanceLog
    template_name = 'attendance/dashboard.html'
    context_object_name = 'logs'
    paginate_by = 50

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            queryset = AttendanceLog.objects.all().select_related('employee')
        else:
            queryset = AttendanceLog.objects.filter(employee__user=user).select_related('employee')

        search = self.request.GET.get('search')
        if search and user.is_staff:
            queryset = queryset.filter(
                Q(employee__name__icontains=search) | 
                Q(employee__employee_id__icontains=search)
            )

        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        if start_date and end_date:
            queryset = queryset.filter(timestamp__date__range=[start_date, end_date])
        else:
            queryset = queryset.filter(timestamp__date=date.today())
        
        return queryset.order_by('timestamp')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        raw_logs = context['logs']
        daily_map = {}

        for log in raw_logs:
            day = log.timestamp.date()
            emp = log.employee
            key = (day, emp.id)

            if key not in daily_map:
                daily_map[key] = {
                    'employee': emp,
                    'date': day,
                    'in': None,
                    'out': None,
                    'lunch_out': None,
                    'lunch_in': None,
                    'tea_out': None,
                    'tea_in': None,
                }

            log_time = log.timestamp.time()

            # --- Business Logic for Categorization ---
            if log.entry_type == 'IN':
                if not daily_map[key]['in'] or log_time < daily_map[key]['in'].timestamp.time():
                    daily_map[key]['in'] = log
                
                # Lunch Return (approx 13:00 - 14:30)
                if time(13, 0) <= log_time <= time(14, 30):
                    daily_map[key]['lunch_in'] = log
                
                # Tea Return (approx 16:00 - 17:00)
                if time(16, 0) <= log_time <= time(17, 0):
                    daily_map[key]['tea_in'] = log

            elif log.entry_type == 'OUT':
                if not daily_map[key]['out'] or log_time > daily_map[key]['out'].timestamp.time():
                    daily_map[key]['out'] = log
                
                # Lunch Exit (approx 12:30 - 13:45)
                if time(12, 30) <= log_time <= time(13, 45):
                    daily_map[key]['lunch_out'] = log
                
                # Tea Exit (approx 15:30 - 16:30)
                if time(15, 30) <= log_time <= time(16, 30):
                    daily_map[key]['tea_out'] = log

        # Attach analytics from your existing Model Method
        for data in daily_map.values():
            # This calls the class method you already had in your model
            data['analytics'] = AttendanceAnalytics.get_daily_summary(data['employee'], data['date'])

        context['daily_summary'] = daily_map.values()
        context['is_manager'] = self.request.user.is_staff
        context['today'] = date.today()
        return context

# 3. Employee Performance Table (Manager Only)
class EmployeeStatsView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'attendance/employee_stats.html'
    def test_func(self): return self.request.user.is_staff
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        employees = Employee.objects.all()
        stats_list = []
        today = date.today()
        start_period = today - timedelta(days=30)
        for emp in employees:
            logs = emp.attendance_logs.filter(timestamp__date__range=[start_period, today])
            days_present = logs.values('timestamp__date').distinct().count()
            stats_list.append({
                'obj': emp, 'days_present': days_present,
                'attendance_pct': round((days_present / 30) * 100, 1)
            })
        context['employee_stats'] = stats_list
        return context

# 4. Registration View
def register_view(request):
    if request.method == 'POST':
        form = EmployeeRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = User.objects.create_user(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            employee = form.save(commit=False)
            employee.user = user
            employee.save()
            return redirect('login')
    else:
        form = EmployeeRegistrationForm()
    return render(request, 'attendance/register.html', {'form': form})