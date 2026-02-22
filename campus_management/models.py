from django.db import models
from django.core.validators import MinValueValidator

class Block(models.Model):
    name = models.CharField(max_length=50, unique=True, help_text="Block Name (e.g., Block 34, Block 38)")
    description = models.TextField(blank=True)
    total_floors = models.PositiveIntegerField(default=1)
    
    def __str__(self):
        return self.name

class Classroom(models.Model):
    ROOM_TYPE_CHOICES = [
        ('lecture', 'Lecture Hall'),
        ('lab', 'Laboratory'),
        ('seminar', 'Seminar Hall'),
        ('workshop', 'Workshop'),
    ]
    
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='classrooms')
    room_number = models.CharField(max_length=10)
    floor = models.IntegerField(default=0)
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    room_type = models.CharField(max_length=20, choices=ROOM_TYPE_CHOICES, default='lecture')
    has_projector = models.BooleanField(default=True)
    has_ac = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)

    class Meta:
        unique_together = ['block', 'room_number']

    def __str__(self):
        return f"{self.block.name} - {self.room_number}"

    @property
    def utilization_rate(self):
        # Calculate utilization based on average enrollment in sessions held in this room
        from attendance.models import AttendanceSession
        from django.db.models import Avg
        avg_enrollment = AttendanceSession.objects.filter(room=self).aggregate(avg=Avg('course__students__id'))['avg'] or 0
        return round((avg_enrollment / self.capacity * 100) if self.capacity > 0 else 0, 1)
