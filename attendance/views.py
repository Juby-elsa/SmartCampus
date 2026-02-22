"""
Enhanced views for Smart Attendance Management System
Includes one-click marking, face recognition, and analytics
"""
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Avg
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.db.models import Sum

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Course, AttendanceSession, AttendanceRecord
from .serializers import (
    CourseSerializer,
    AttendanceSessionSerializer,
    AttendanceRecordSerializer,
    AttendanceMarkSerializer,
    FaceRecognitionAttendanceSerializer
)

from accounts.models import Student, Faculty
from campus_management.models import Classroom
from .face_recognition import recognize_faces_from_bytes, batch_recognize_faces


# ============================================================================
# FACULTY WEB VIEWS
# ============================================================================

@login_required
def faculty_dashboard(request):
    """Enhanced faculty dashboard with attendance statistics"""
    try:
        faculty = request.user.faculty_profile
    except Faculty.DoesNotExist:
        return redirect('login')

    courses = Course.objects.filter(
        faculty=faculty,
        is_active=True
    ).prefetch_related('students')
    
    # Get recent sessions
    recent_sessions = AttendanceSession.objects.filter(
        faculty=faculty
    ).select_related('course').order_by('-date', '-start_time')[:5]
    
    # Calculate statistics
    total_sessions = AttendanceSession.objects.filter(faculty=faculty, status='completed').count()
    total_students = Student.objects.filter(course__faculty=faculty, is_active=True).distinct().count()

    context = {
        'courses': courses,
        'recent_sessions': recent_sessions,
        'total_sessions': total_sessions,
        'total_students': total_students,
    }
    
    return render(request, 'accounts/faculty_dashboard.html', context)


@login_required
def mark_attendance_web(request, course_id=None):
    """Enhanced web view for faculty to mark attendance with one-click interface"""
    if request.user.user_type != 'faculty':
        return redirect('dashboard')
    
    faculty = request.user.faculty_profile
    
    if course_id:
        course = get_object_or_404(Course, id=course_id, faculty=faculty)
        students = Student.objects.filter(course=course, is_active=True).select_related('user')
        
        if request.method == 'POST':
            # Create a session
            session = AttendanceSession.objects.create(
                course=course,
                faculty=faculty,
                date=timezone.now().date(),
                start_time=timezone.now().time(),
                status='completed',
                location=request.POST.get('location', ''),
                notes=request.POST.get('notes', '')
            )
            
            present_student_ids = request.POST.getlist('student_ids')
            
            for student in students:
                status_value = 'present' if str(student.id) in present_student_ids else 'absent'
                
                record = AttendanceRecord.objects.create(
                    session=session,
                    student=student,
                    status=status_value,
                    marked_by=faculty,
                    marked_via='manual'
                )
                
                # Trigger notification
                from notifications.tasks import send_attendance_notification
                try:
                    send_attendance_notification(record.id)
                except Exception as e:
                    print(f"Notification error: {e}")
            
            return redirect('attendance_dashboard')

        return render(request, 'attendance/mark_attendance.html', {
            'course': course,
            'students': students
        })
    
    courses = Course.objects.filter(faculty=faculty, is_active=True)
    return render(request, 'attendance/select_course.html', {'courses': courses})


@login_required
def face_recognition_attendance_view(request):
    """Web view for CCTV/image upload based attendance"""
    if request.user.user_type != 'faculty':
        return redirect('dashboard')
    
    faculty = request.user.faculty_profile
    courses = Course.objects.filter(faculty=faculty, is_active=True)
    
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        course = get_object_or_404(Course, id=course_id, faculty=faculty)
        
        # Handle multiple image uploads
        images = request.FILES.getlist('images')
        
        if not images:
            return JsonResponse({'error': 'No images uploaded'}, status=400)
        
        # Process images
        results = batch_recognize_faces(images, course_id=course_id)
        
        # Create session
        session = AttendanceSession.objects.create(
            course=course,
            faculty=faculty,
            date=timezone.now().date(),
            start_time=timezone.now().time(),
            status='completed',
            notes='Marked via face recognition'
        )
        
        # Collect all recognized students
        recognized_student_ids = set()
        for result in results:
            for student_data in result.get('recognized', []):
                recognized_student_ids.add(student_data['student_id'])
        
        # Mark attendance for all students in course
        students = Student.objects.filter(course=course, is_active=True)
        
        for student in students:
            if student.id in recognized_student_ids:
                # Find confidence score
                confidence = None
                for result in results:
                    for student_data in result.get('recognized', []):
                        if student_data['student_id'] == student.id:
                            confidence = student_data.get('confidence')
                            break
                
                record = AttendanceRecord.objects.create(
                    session=session,
                    student=student,
                    status='present',
                    marked_by=faculty,
                    marked_via='face_recognition',
                    confidence_score=confidence
                )
            else:
                record = AttendanceRecord.objects.create(
                    session=session,
                    student=student,
                    status='absent',
                    marked_by=faculty,
                    marked_via='face_recognition'
                )
            
            # Send notification
            from notifications.tasks import send_attendance_notification
            try:
                send_attendance_notification(record.id)
            except Exception as e:
                print(f"Notification error: {e}")
        
        return JsonResponse({
            'success': True,
            'session_id': session.id,
            'total_recognized': len(recognized_student_ids),
            'results': results
        })
    
    return render(request, 'attendance/face_recognition_upload.html', {
        'courses': courses
    })


@login_required
def attendance_dashboard(request):
    """Attendance analytics dashboard for faculty"""
    if request.user.user_type != 'faculty':
        return redirect('dashboard')
    
    faculty = request.user.faculty_profile
    courses = Course.objects.filter(faculty=faculty, is_active=True)
    
    # Get course statistics
    course_stats = []
    for course in courses:
        stats = course.get_attendance_stats()
        stats['course'] = course
        course_stats.append(stats)
    
    # Recent sessions
    recent_sessions = AttendanceSession.objects.filter(
        faculty=faculty,
        status='completed'
    ).select_related('course').order_by('-date', '-start_time')[:10]
    
    # Low attendance students
    low_attendance_students = []
    for course in courses:
        students = Student.objects.filter(course=course, is_active=True)
        for student in students:
            total = AttendanceRecord.objects.filter(student=student, session__course=course).count()
            if total > 0:
                present = AttendanceRecord.objects.filter(student=student, session__course=course, status='present').count()
                percentage = (present / total) * 100
                if percentage < 75:
                    low_attendance_students.append({
                        'student': student,
                        'course': course,
                        'percentage': round(percentage, 2),
                        'total': total,
                        'present': present
                    })
    
    context = {
        'course_stats': course_stats,
        'recent_sessions': recent_sessions,
        'low_attendance_students': low_attendance_students
    }
    
    return render(request, 'attendance/attendance_dashboard.html', context)


@login_required
def schedule_remedial_class(request):
    """Faculty view to schedule a remedial/make-up class"""
    if request.user.user_type != 'faculty':
        return redirect('dashboard')
    
    faculty = request.user.faculty_profile
    courses = Course.objects.filter(faculty=faculty, is_active=True)
    classrooms = Classroom.objects.filter(is_available=True)
    
    if request.method == 'POST':
        import random
        import string
        
        course_id = request.POST.get('course_id')
        room_id = request.POST.get('room_id')
        session_type = request.POST.get('session_type', 'remedial')
        
        # Generate 6-digit alphanumeric code
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        
        course = get_object_or_404(Course, id=course_id, faculty=faculty)
        room = get_object_or_404(Classroom, id=room_id)
        
        session = AttendanceSession.objects.create(
            course=course,
            faculty=faculty,
            session_type=session_type,
            date=timezone.now().date(),
            start_time=timezone.now().time(),
            status='ongoing',
            room=room,
            remedial_code=code,
            notes=request.POST.get('notes', '')
        )
        
        messages.success(request, f"Remedial class scheduled! Share this code with students: {code}")
        return render(request, 'attendance/remedial_code_display.html', {'session': session})

    return render(request, 'attendance/schedule_remedial.html', {
        'courses': courses,
        'classrooms': classrooms
    })

@login_required
def mark_remedial_attendance(request):
    """Student view to mark attendance using a code"""
    if request.user.user_type != 'student':
        return redirect('dashboard')
    
    if request.method == 'POST':
        code = request.POST.get('code', '').upper()
        session = AttendanceSession.objects.filter(remedial_code=code, status='ongoing').first()
        
        if not session:
            messages.error(request, "Invalid or expired remedial code.")
            return redirect('mark_remedial_attendance')
        
        student = request.user.student_profile
        
        # Check if already marked
        if AttendanceRecord.objects.filter(session=session, student=student).exists():
            messages.warning(request, "You have already marked attendance for this session.")
        else:
            record = AttendanceRecord.objects.create(
                session=session,
                student=student,
                status='present',
                marked_via='code'
            )
            messages.success(request, f"Attendance marked for {session.course.name}!")
        
        return redirect('student_attendance')

    return render(request, 'attendance/mark_remedial.html')

@login_required
def remedial_attendance_report(request):
    """View to see remedial attendance details"""
    if request.user.user_type == 'faculty':
        sessions = AttendanceSession.objects.filter(
            faculty=request.user.faculty_profile, 
            session_type__in=['remedial', 'makeup']
        ).order_by('-date', '-start_time')
    else:
        sessions = AttendanceSession.objects.filter(
            records__student=request.user.student_profile,
            session_type__in=['remedial', 'makeup']
        ).order_by('-date', '-start_time')
        
    return render(request, 'attendance/remedial_report.html', {'sessions': sessions})


# ============================================================================
# STUDENT WEB VIEWS
# ============================================================================

@login_required
def student_attendance_view(request):
    """Enhanced web view for students to see their attendance"""
    if request.user.user_type != 'student':
        return redirect('dashboard')
    
    student = request.user.student_profile
    
    # Get attendance summary per course
    attendance_summary = []
    
    if student.course:
        total = AttendanceRecord.objects.filter(student=student, session__course=student.course).count()
        present = AttendanceRecord.objects.filter(student=student, session__course=student.course, status='present').count()
        absent = AttendanceRecord.objects.filter(student=student, session__course=student.course, status='absent').count()
        
        percentage = (present / total * 100) if total > 0 else 0
        
        attendance_summary.append({
            'course': student.course,
            'total': total,
            'present': present,
            'absent': absent,
            'percentage': round(percentage, 2),
            'is_low': percentage < 75
        })
    
    # Recent attendance records
    recent_records = AttendanceRecord.objects.filter(
        student=student
    ).select_related('session__course').order_by('-marked_at')[:10]
    
    context = {
        'summary': attendance_summary,
        'recent_records': recent_records
    }
    
    return render(request, 'attendance/student_attendance.html', context)


# ============================================================================
# API VIEWSETS
# ============================================================================

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related('faculty__user').all()
    serializer_class = CourseSerializer


class AttendanceSessionViewSet(viewsets.ViewSet):

    @action(detail=False, methods=['post'])
    def mark_attendance(self, request):
        """API endpoint for one-click attendance marking"""
        serializer = AttendanceMarkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course = serializer.validated_data['course']
        present_students = serializer.validated_data['present_students']

        # Get faculty from request user or use first faculty
        try:
            faculty = request.user.faculty_profile
        except:
            faculty = Faculty.objects.first()

        session = AttendanceSession.objects.create(
            course=course,
            faculty=faculty,
            date=timezone.now().date(),
            start_time=timezone.now().time(),
            status='completed'
        )

        students = Student.objects.filter(course=course, is_active=True)

        present = 0
        absent = 0

        for student in students:
            if student in present_students:
                status_value = 'present'
                present += 1
            else:
                status_value = 'absent'
                absent += 1

            attendance_record = AttendanceRecord.objects.create(
                session=session,
                student=student,
                status=status_value,
                marked_by=faculty,
                marked_via='manual'
            )
            
            # Send notification
            from notifications.tasks import send_attendance_notification
            try:
                send_attendance_notification(attendance_record.id)
            except Exception as e:
                print(f"Notification error: {e}")

        return Response({
            "message": "Attendance marked successfully",
            "session_id": session.id,
            "present": present,
            "absent": absent
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def face_recognition_attendance(self, request):
        """API endpoint for face recognition based attendance"""
        serializer = FaceRecognitionAttendanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        image = request.FILES.get("image")
        course_id = request.data.get("course_id")
        
        if not image:
            return Response({"error": "Image required"}, status=400)

        recognized_result = recognize_faces_from_bytes(image.read(), course_id=course_id)

        return Response({
            "recognized_students": recognized_result,
            "status": "Face recognition completed"
        })
    
    @action(detail=False, methods=['post'])
    def bulk_face_recognition(self, request):
        """API endpoint for bulk image upload (CCTV support)"""
        images = request.FILES.getlist('images')
        course_id = request.data.get('course_id')
        
        if not images:
            return Response({"error": "No images provided"}, status=400)
        
        results = batch_recognize_faces(images, course_id=course_id)
        
        return Response({
            "total_images": len(images),
            "results": results
        })


class AttendanceRecordViewSet(viewsets.ModelViewSet):
    queryset = AttendanceRecord.objects.select_related(
        'student__user',
        'session__course'
    ).all()
    serializer_class = AttendanceRecordSerializer
