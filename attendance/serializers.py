from rest_framework import serializers
from .models import Course, AttendanceSession, AttendanceRecord
from accounts.serializers import StudentSerializer, FacultySerializer

class CourseSerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(source='faculty.user.get_full_name', read_only=True)
    
    class Meta:
        model = Course
        fields = [
            'id', 'code', 'name', 'description', 'credits',
            'faculty', 'faculty_name', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class AttendanceSessionSerializer(serializers.ModelSerializer):
    course_name = serializers.CharField(source='course.name', read_only=True)
    course_code = serializers.CharField(source='course.code', read_only=True)
    faculty_name = serializers.CharField(source='faculty.user.get_full_name', read_only=True)
    total_students = serializers.SerializerMethodField()
    present_count = serializers.SerializerMethodField()
    absent_count = serializers.SerializerMethodField()
    
    class Meta:
        model = AttendanceSession
        fields = [
            'id', 'course', 'course_name', 'course_code', 'faculty', 'faculty_name',
            'date', 'start_time', 'end_time', 'status', 'location', 'notes',
            'total_students', 'present_count', 'absent_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_total_students(self, obj):
        from accounts.models import Student
        return Student.objects.filter(course=obj.course, is_active=True).count() if obj.course else 0
    
    def get_present_count(self, obj):
        return obj.records.filter(status__in=['present', 'late']).count()
    
    def get_absent_count(self, obj):
        return obj.records.filter(status='absent').count()


class AttendanceRecordSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)
    student_id = serializers.IntegerField(write_only=True, required=False)
    marked_by_name = serializers.CharField(source='marked_by.user.get_full_name', read_only=True)
    session_info = serializers.SerializerMethodField()
    
    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'session', 'session_info', 'student', 'student_id',
            'status', 'marked_at', 'marked_by', 'marked_by_name',
            'marked_via', 'remarks'
        ]
        read_only_fields = ['id', 'marked_at']
    
    def get_session_info(self, obj):
        return {
            'id': obj.session.id,
            'course': obj.session.course.code,
            'date': obj.session.date,
            'time': str(obj.session.start_time)
        }


class AttendanceMarkSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    student_ids = serializers.ListField(child=serializers.IntegerField())
    status = serializers.ChoiceField(choices=['present', 'absent', 'late', 'excused'], default='present')
    remarks = serializers.CharField(required=False, allow_blank=True)


class FaceRecognitionAttendanceSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    image = serializers.ImageField()
    course_id = serializers.IntegerField(required=False)
