from rest_framework import serializers
from .models import AttendanceLog
from employees.models import Employee

class AttendanceLogSerializer(serializers.ModelSerializer):
    # We use employee_id (string) to look up the actual Employee object
    employee_id_str = serializers.CharField(source='employee.employee_id', read_only=True)

    class Meta:
        model = AttendanceLog
        fields = [
            'id', 'employee', 'employee_id_str', 'timestamp', 
            'entry_type', 'detection_confidence', 
            'camera_status', 'snapshot_image'
        ]
        read_only_fields = ['entry_type'] # Backend determines this