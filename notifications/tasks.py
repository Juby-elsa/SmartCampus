"""
Celery tasks for sending notifications
"""
from celery import shared_task
from django.utils import timezone
from .models import Notification
from attendance.models import AttendanceRecord
from django.conf import settings


@shared_task
def send_attendance_notification(attendance_record_id):
    """
    Send notification to student and parent about attendance
    
    Args:
        attendance_record_id: ID of the AttendanceRecord
    """
    try:
        record = AttendanceRecord.objects.select_related('student', 'session__course').get(
            id=attendance_record_id
        )
        
        student = record.student
        course = record.session.course
        
        # 1. Send Attendance Receipt (For BOTH Present and Absent)
        status_msg = "PRESENT" if record.status == 'present' else "ABSENT" if record.status == 'absent' else record.status.upper()
        
        subject = f"Attendance Update: {course.code} - {status_msg}"
        message = f"""
        Dear {student.user.first_name},
        
        Your attendance for {course.name} ({course.code}) on {record.session.date} has been marked as: {status_msg}.
        
        Date: {record.session.date}
        Time: {record.session.time if hasattr(record.session, 'time') else record.session.start_time}
        """

        notification = Notification.objects.create(
            student=student,
            attendance_record=record,
            notification_type=f'attendance_{record.status}',
            title=subject,
            message=message,
            status='sent'
        )

        if settings.ENABLE_EMAIL_NOTIFICATIONS and student.user.email:
             from .utils import send_notification_email
             send_notification_email(subject, message, student.user.email)
             notification.student_notified = True
             
             # Simulate sending to parent as well
             if student.parent_email:
                 parent_subject = f"Parent Alert: Attendance Update for {student.user.get_full_name()}"
                 parent_message = f"""
                 Dear {student.parent_name},
                 
                 This is an automated update regarding your ward's attendance.
                 Course: {course.name} ({course.code})
                 Date: {record.session.date}
                 Status: {status_msg}
                 
                 Current attendance percentage: {record.student.course.get_attendance_stats()['avg_attendance'] if record.student.course else 'N/A'}%
                 """
                 send_notification_email(parent_subject, parent_message, student.parent_email)
                 notification.parent_notified = True
             
             notification.save()

        # 2. Check for Low Attendance (< 75%)
        # Calculate total sessions for this course
        total_sessions = AttendanceRecord.objects.filter(student=student, session__course=course).count()
        present_sessions = AttendanceRecord.objects.filter(student=student, session__course=course, status='present').count()
        
        if total_sessions > 0:
            percentage = (present_sessions / total_sessions) * 100
            
            if percentage < 75.0:
                warning_subject = f"⚠️ Low Attendance Warning: {course.code}"
                warning_message = f"""
                Dear {student.user.first_name},
                
                Your attendance in {course.name} ({course.code}) has dropped to {percentage:.1f}%.
                This is below the required 75%. Please ensure you attend future classes to avoid debarment.
                
                Total Classes: {total_sessions}
                Attended: {present_sessions}
                """
                
                # Check if we recently sent a warning to avoid spamming (optional, but good practice)
                # For now, we send it every time it's low as per request "warning message too"
                
                Notification.objects.create(
                    student=student,
                    notification_type='attendance_warning',
                    title=warning_subject,
                    message=warning_message,
                    status='sent'
                )
                
                if settings.ENABLE_EMAIL_NOTIFICATIONS and student.user.email:
                     send_notification_email(warning_subject, warning_message, student.user.email)

        return f"Notifications sent for {student.enrollment_number}"
        
    except AttendanceRecord.DoesNotExist:
        return f"Attendance record {attendance_record_id} not found"
    except Exception as e:
        # Create failed notification record
        try:
            record = AttendanceRecord.objects.get(id=attendance_record_id)
            Notification.objects.create(
                student=record.student,
                attendance_record=record,
                notification_type='attendance_absent',
                title='Attendance Notification Failed',
                message=str(e),
                status='failed'
            )
        except:
            pass
        return f"Error sending notification: {str(e)}"


@shared_task
def send_bulk_attendance_notifications(session_id):
    """
    Send notifications for all absent students in a session
    
    Args:
        session_id: ID of the AttendanceSession
    """
    from attendance.models import AttendanceSession
    
    try:
        session = AttendanceSession.objects.get(id=session_id)
        absent_records = session.records.filter(status='absent')
        
        for record in absent_records:
            send_attendance_notification.delay(record.id)
        
        return f"Notifications queued for {absent_records.count()} absent students"
    except AttendanceSession.DoesNotExist:
        return f"Session {session_id} not found"

