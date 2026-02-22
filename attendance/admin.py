from django.contrib import admin
from .models import Course, AttendanceSession, AttendanceRecord


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'faculty', 'credits', 'is_active']
    list_filter = ['is_active', 'faculty']
    search_fields = ['code', 'name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ['course', 'faculty', 'date', 'start_time', 'status']
    list_filter = ['status', 'date', 'course']
    search_fields = ['course__code', 'course__name', 'faculty__user__username']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'session', 'status', 'marked_at', 'marked_via']
    list_filter = ['status', 'marked_via', 'marked_at']
    search_fields = ['student__enrollment_number', 'student__user__username', 'session__course__code']
    readonly_fields = ['marked_at']
    date_hierarchy = 'marked_at'

