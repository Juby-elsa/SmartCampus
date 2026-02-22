from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Student, Faculty

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'user_type', 'phone_number']
        read_only_fields = ['id']


class StudentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    course_name = serializers.CharField(source='course.name', read_only=True)
    
    class Meta:
        model = Student
        fields = [
            'id', 'user', 'enrollment_number', 'course', 'course_name',
            'semester', 'parent_name', 'parent_phone', 'parent_email',
            'photo', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class FacultySerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Faculty
        fields = [
            'id', 'user', 'employee_id', 'department', 'designation',
            'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

