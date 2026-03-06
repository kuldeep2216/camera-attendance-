from django.contrib import admin
from .models import AttendanceLog

@admin.register(AttendanceLog)
class AttendanceLogAdmin(admin.ModelAdmin):
    list_display = ('employee', 'timestamp', 'entry_type', 'detection_confidence')
    list_filter = ('entry_type', 'timestamp')
    readonly_fields = ('timestamp',) # Prevent manual editing of time