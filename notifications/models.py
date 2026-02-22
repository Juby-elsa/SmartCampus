from django.db import models
from accounts.models import Student, Faculty
from attendance.models import AttendanceRecord


class Notification(models.Model):
    """Notification model for students and parents"""
    NOTIFICATION_TYPES = [
        ('attendance_absent', 'Absent from Class'),
        ('attendance_late', 'Late to Class'),
        ('attendance_reminder', 'Attendance Reminder'),
        ('general', 'General Notification'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='notifications')
    attendance_record = models.ForeignKey(
        AttendanceRecord, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='notifications'
    )
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    sent_to_student = models.BooleanField(default=True)
    sent_to_parent = models.BooleanField(default=True)
    student_notified = models.BooleanField(default=False)
    parent_notified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.enrollment_number} - {self.title}"

