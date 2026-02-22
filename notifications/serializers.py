from rest_framework import serializers
from .models import Notification
from accounts.serializers import StudentSerializer


class NotificationSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)
    course_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Notification
        fields = [
            'id', 'student', 'attendance_record', 'notification_type',
            'title', 'message', 'status', 'sent_to_student', 'sent_to_parent',
            'student_notified', 'parent_notified', 'created_at', 'sent_at',
            'course_info'
        ]
        read_only_fields = ['id', 'created_at', 'sent_at']
    
    def get_course_info(self, obj):
        if obj.attendance_record and obj.attendance_record.session:
            return {
                'course_code': obj.attendance_record.session.course.code,
                'course_name': obj.attendance_record.session.course.name,
                'date': obj.attendance_record.session.date,
            }
        return None

