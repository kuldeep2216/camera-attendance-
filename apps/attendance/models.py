# apps/attendance/models.py

from django.db import models
from apps.employees.models import Employee

class AttendanceLog(models.Model):
    """
    Stores every detection event.
    Multiple entries per day are supported (IN/OUT logic).
    """
    
    class EntryType(models.TextChoices):
        IN = 'IN', 'Entry'
        OUT = 'OUT', 'Exit'

    # Relation to Employee
    employee = models.ForeignKey(
        Employee, 
        on_delete=models.CASCADE, 
        related_name='attendance_logs'
    )
    
    # The exact time the face was recognized
    timestamp = models.DateTimeField(
        db_index=True
    )
    
    # Determined by the Service Layer (IN or OUT)
    entry_type = models.CharField(
        max_length=3, 
        choices=EntryType.choices
    )
    
    # Confidence score from DeepFace (0.0 to 100.0)
    detection_confidence = models.FloatField()
    
    # The actual frame captured when the person was detected
    snapshot_image = models.ImageField(
        upload_to='attendance_snapshots/'
    )

    class Meta:
        verbose_name = "Attendance Log"
        verbose_name_plural = "Attendance Logs"
        # Most recent logs appear first
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.employee.name} | {self.entry_type} | {self.timestamp.strftime('%Y-%m-%d %H:%M')}"