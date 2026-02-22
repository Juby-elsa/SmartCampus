from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Notification.objects.select_related('student__user', 'attendance_record__session__course').all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['student', 'notification_type', 'status', 'student_notified', 'parent_notified']
    
    def get_queryset(self):
        """Filter notifications based on user type"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.user_type == 'student':
            # Students can only see their own notifications
            try:
                student = user.student_profile
                queryset = queryset.filter(student=student)
            except:
                queryset = queryset.none()
        elif user.user_type == 'faculty':
            # Faculty can see all notifications
            pass
        elif user.user_type == 'admin':
            # Admins can see all notifications
            pass
        else:
            queryset = queryset.none()
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread notifications for the current user"""
        queryset = self.get_queryset().filter(status='sent')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark notification as read (simulated)"""
        notification = self.get_object()
        # In a real system, you might have a 'read' field
        return Response({'message': 'Notification marked as read'})


# =========================
# WEB VIEWS
# =========================
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ManualNotificationForm
from .utils import send_notification_email

def send_notification_view(request):
    """View to send manual email notifications"""
    if request.method == 'POST':
        form = ManualNotificationForm(request.POST)
        if form.is_valid():
            recipient = form.cleaned_data['recipient_email']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']
            
            if send_notification_email(subject, message, recipient):
                messages.success(request, f"Email sent successfully to {recipient}")
                return redirect('dashboard')
            else:
                messages.error(request, "Failed to send email. Check console logs.")
    else:
        form = ManualNotificationForm()
    
    return render(request, 'notifications/send_notification.html', {'form': form})

