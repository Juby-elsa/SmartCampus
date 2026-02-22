from django.contrib import admin
from .models import RemedialSession, RemedialAttendance

@admin.register(RemedialSession)
class RemedialSessionAdmin(admin.ModelAdmin):
    list_display = ('course', 'faculty', 'date_time', 'code', 'classroom')
    search_fields = ('course__name', 'course__code', 'faculty__user__first_name', 'code')
    list_filter = ('date_time', 'course')

@admin.register(RemedialAttendance)
class RemedialAttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'session', 'timestamp')
    search_fields = ('student__user__username', 'session__course__name', 'session__code')
    list_filter = ('timestamp', 'session')
