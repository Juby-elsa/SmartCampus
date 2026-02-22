from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Count, Q


class Course(models.Model):
    """Course/Subject model"""
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    credits = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(6)])
    faculty = models.ForeignKey('accounts.Faculty', on_delete=models.SET_NULL, null=True, related_name='courses')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    def get_total_sessions(self):
        """Get total number of attendance sessions for this course"""
        return self.attendance_sessions.filter(status='completed').count()
    
    def get_attendance_stats(self):
        """Get attendance statistics for this course"""
        total_sessions = self.get_total_sessions()
        if total_sessions == 0:
            return {'total_sessions': 0, 'avg_attendance': 0}
        
        total_records = AttendanceRecord.objects.filter(session__course=self)
        present_count = total_records.filter(status='present').count()
        total_count = total_records.count()
        
        avg_attendance = (present_count / total_count * 100) if total_count > 0 else 0
        
        return {
            'total_sessions': total_sessions,
            'avg_attendance': round(avg_attendance, 2),
            'total_students': self.students.filter(is_active=True).count()
        }


class AttendanceSession(models.Model):
    """Attendance session for a course"""
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    SESSION_TYPE_CHOICES = [
        ('regular', 'Regular Class'),
        ('remedial', 'Remedial Class'),
        ('makeup', 'Make-up Class'),
    ]
    
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='attendance_sessions')
    faculty = models.ForeignKey('accounts.Faculty', on_delete=models.CASCADE, related_name='conducted_sessions')
    session_type = models.CharField(max_length=20, choices=SESSION_TYPE_CHOICES, default='regular')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    location = models.CharField(max_length=200, blank=True)
    room = models.ForeignKey('campus_management.Classroom', on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions')
    remedial_code = models.CharField(max_length=6, blank=True, null=True, help_text="6-digit code for remedial class attendance")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', '-start_time']
        unique_together = ['course', 'date', 'start_time']
    
    def __str__(self):
        return f"{self.course.code} - {self.date} {self.start_time}"
    
    def get_attendance_summary(self):
        """Get attendance summary for this session"""
        records = self.records.all()
        total = records.count()
        present = records.filter(status='present').count()
        absent = records.filter(status='absent').count()
        late = records.filter(status='late').count()
        
        return {
            'total': total,
            'present': present,
            'absent': absent,
            'late': late,
            'percentage': round((present / total * 100) if total > 0 else 0, 2)
        }


class AttendanceRecord(models.Model):
    """Individual attendance record for a student"""
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
    ]
    
    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name='records')
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, related_name='attendance_records')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='absent')
    marked_at = models.DateTimeField(auto_now_add=True)
    marked_by = models.ForeignKey('accounts.Faculty', on_delete=models.SET_NULL, null=True, related_name='marked_attendances')
    marked_via = models.CharField(max_length=20, default='manual')  # 'manual', 'face_recognition', 'cctv'
    confidence_score = models.FloatField(null=True, blank=True, help_text='Confidence score for face recognition (0-1)')
    remarks = models.CharField(max_length=200, blank=True)
    
    class Meta:
        ordering = ['-marked_at']
        unique_together = ['session', 'student']
    
    def __str__(self):
        return f"{self.student.enrollment_number} - {self.session} - {self.status}"

