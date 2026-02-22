from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['student', 'title', 'notification_type', 'status', 'student_notified', 'parent_notified', 'created_at']
    list_filter = ['notification_type', 'status', 'student_notified', 'parent_notified', 'created_at']
    search_fields = ['student__enrollment_number', 'title', 'message']
    readonly_fields = ['created_at', 'sent_at']
    date_hierarchy = 'created_at'

