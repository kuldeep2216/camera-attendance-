import uuid
import os
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_delete
from django.dispatch import receiver

def get_employee_photo_path(instance, filename):
    """
    Automatically renames the file to match the employee_id.
    Example: 'my_photo.jpg' uploaded for EMP102 -> 'employee_references/EMP102.jpg'
    """
    ext = filename.split('.')[-1]
    filename = f"{instance.employee_id}.{ext}"
    return os.path.join('employee_references/', filename)

class Employee(models.Model):
    id = models.UUIDField(
        primary_key=True, 
        default=uuid.uuid4, 
        editable=False
    )
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='employee_profile', 
        null=True, 
        blank=True
    )
    
    employee_id = models.CharField(
        max_length=50, 
        unique=True, 
        db_index=True
    )
    
    name = models.CharField(
        max_length=255
    )
    
    # Updated: Now uses the renaming function
    photo = models.ImageField(
        upload_to=get_employee_photo_path
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = "Employee"
        verbose_name_plural = "Employees"
        ordering = ['name']

    def __str__(self):
        return f"{self.employee_id} - {self.name}"

    def save(self, *args, **kwargs):
        """Delete old photo file if a new one is uploaded during update."""
        try:
            old_obj = Employee.objects.get(pk=self.pk)
            if old_obj.photo and self.photo != old_obj.photo:
                if os.path.isfile(old_obj.photo.path):
                    os.remove(old_obj.photo.path)
        except Employee.DoesNotExist:
            pass
        super().save(*args, **kwargs)

# --- SIGNALS FOR CLEANUP ---

@receiver(post_delete, sender=Employee)
def auto_delete_file_on_delete(sender, instance, **kwargs):
    """Deletes photo file from filesystem when corresponding Employee object is deleted."""
    if instance.photo:
        if os.path.isfile(instance.photo.path):
            os.remove(instance.photo.path)