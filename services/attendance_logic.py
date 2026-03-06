# services/attendance_logic.py
from datetime import datetime, timedelta
from apps.attendance.models import AttendanceLog
from core.business_rules import *

class AttendanceService:
    """Handles the logic for the Camera API"""
    @staticmethod
    def determine_entry_type(employee):
        today = datetime.now().date()
        last_log = AttendanceLog.objects.filter(
            employee=employee,
            timestamp__date=today
        ).order_by('-timestamp').first()

        if not last_log or last_log.entry_type == AttendanceLog.EntryType.OUT:
            return AttendanceLog.EntryType.IN
        return AttendanceLog.EntryType.OUT

class AttendanceAnalytics:
    """Handles the logic for the UI Dashboards"""
    @staticmethod
    def get_daily_summary(employee, date):
        logs = AttendanceLog.objects.filter(
            employee=employee, 
            timestamp__date=date
        ).order_by('timestamp')
        
        if not logs.exists():
            return {"status": "ABSENT", "net_hours": timedelta(0)}

        first_in = logs.filter(entry_type='IN').first()
        last_out = logs.filter(entry_type='OUT').last()

        # 1. Late Arrival Calculation
        is_late = False
        arrival_time = first_in.timestamp.time() if first_in else None
        if arrival_time and arrival_time > LATE_THRESHOLD:
            is_late = True

        # 2. Early Departure Calculation
        is_early = False
        departure_time = last_out.timestamp.time() if last_out else None
        if departure_time and departure_time < EARLY_EXIT_THRESHOLD:
            is_early = True

        # 3. Lunch & Break Calculation
        total_break_time = timedelta()
        lunch_duration = timedelta()
        
        log_list = list(logs)
        for i in range(len(log_list) - 1):
            current_log = log_list[i]
            next_log = log_list[i+1]
            
            if current_log.entry_type == 'OUT' and next_log.entry_type == 'IN':
                break_duration = next_log.timestamp - current_log.timestamp
                total_break_time += break_duration
                
                # Check if this break happened during lunch hours
                if LUNCH_START <= current_log.timestamp.time() <= LUNCH_END:
                    lunch_duration += break_duration

        # 4. Net Work Hours
        gross_time = timedelta(0)
        if first_in and last_out:
            gross_time = last_out.timestamp - first_in.timestamp
        
        net_work_hours = gross_time - total_break_time

        return {
            "first_in": first_in,
            "last_out": last_out,
            "is_late": is_late,
            "is_early": is_early,
            "lunch_duration": lunch_duration,
            "net_hours": net_work_hours,
            "status": "PRESENT"
        }