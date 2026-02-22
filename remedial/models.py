from django.db import models
from django.utils import timezone
import random
import string

class RemedialSession(models.Model):
    faculty = models.ForeignKey('accounts.Faculty', on_delete=models.CASCADE, related_name='remedial_sessions')
    course = models.ForeignKey('attendance.Course', on_delete=models.CASCADE, related_name='remedial_sessions')
    date_time = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=60)
    classroom = models.ForeignKey('campus_management.Classroom', on_delete=models.SET_NULL, null=True, blank=True, related_name='remedial_sessions')
    online_link = models.URLField(max_length=500, blank=True, null=True)
    description = models.TextField(blank=True)
    code = models.CharField(max_length=6, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_time']

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = self.generate_unique_code()
        super().save(*args, **kwargs)

    def generate_unique_code(self):
        length = 6
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
            if not RemedialSession.objects.filter(code=code).exists():
                return code

    def is_session_active(self):
        now = timezone.now()
        start_time = self.date_time - timezone.timedelta(minutes=15)
        # Allow marking up to 2 hours after session starts (or session duration + 1hr)
        flexible_end_time = self.date_time + timezone.timedelta(minutes=120)
        return start_time <= now <= flexible_end_time

    def __str__(self):
        return f"Remedial: {self.course.name} ({self.date_time.strftime('%Y-%m-%d %H:%M')})"

class RemedialAttendance(models.Model):
    session = models.ForeignKey(RemedialSession, on_delete=models.CASCADE, related_name='attendance_records')
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, related_name='remedial_attendances')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['session', 'student']
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.session.course.code}"
