from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import RemedialSession, RemedialAttendance
from accounts.models import Student, Faculty
from attendance.models import Course
from campus_management.models import Classroom
from django.http import JsonResponse

# AI Enhancements & Helpers

def get_smart_scheduling_recommendation(faculty, course):
    """Basic rule-based logic for scheduling recommendations"""
    # Prefer mornings for remedial or slots after 4 PM
    # In a real system, this would check classroom availability and faculty schedule
    classrooms = Classroom.objects.filter(is_available=True)
    if classrooms.exists():
        best_room = classrooms.order_by('-capacity').first()
        return f"{best_room} is recommended for high capacity."
    return "No classrooms currently available."

def predict_class_rush(session):
    """Simple statistical prediction based on course enrollment"""
    # Mock prediction: 70-90% of students usually attend remedial classes
    import random
    if session.course.students.exists():
        total_students = session.course.students.count()
        expected_turnout = int(total_students * random.uniform(0.7, 0.9))
        confidence = random.randint(80, 95)
        return {
            'expected_turnout': expected_turnout,
            'percentage': int((expected_turnout / total_students) * 100) if total_students > 0 else 0,
            'confidence': confidence
        }
    return {'expected_turnout': 0, 'percentage': 0, 'confidence': 50}

@login_required
def schedule_remedial(request):
    """Faculty view to schedule a remedial class"""
    if request.user.user_type != 'faculty':
        return redirect('dashboard')
    
    faculty = request.user.faculty_profile
    courses = Course.objects.filter(faculty=faculty, is_active=True)
    classrooms = Classroom.objects.filter(is_available=True)
    
    # AI Recommendation
    recommendation = get_smart_scheduling_recommendation(faculty, courses.first() if courses.exists() else None)
    
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        classroom_id = request.POST.get('classroom_id')
        date_time_str = request.POST.get('date_time')
        duration = request.POST.get('duration', 60)
        description = request.POST.get('description', '')
        online_link = request.POST.get('online_link', '')
        
        course = get_object_or_404(Course, id=course_id)
        classroom = get_object_or_404(Classroom, id=classroom_id) if classroom_id else None
        
        try:
            date_time = timezone.datetime.fromisoformat(date_time_str)
            if timezone.is_naive(date_time):
                date_time = timezone.make_aware(date_time)
        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect('remedial:schedule_remedial')

        session = RemedialSession.objects.create(
            faculty=faculty,
            course=course,
            date_time=date_time,
            duration_minutes=duration,
            classroom=classroom,
            online_link=online_link,
            description=description
        )
        
        # Automated Notification Alert
        try:
            from notifications.models import Notification
            students = Student.objects.filter(course=course, is_active=True)
            for student in students:
                Notification.objects.create(
                    student=student,
                    title="New Remedial Class Scheduled",
                    message=f"A remedial session for {course.name} has been scheduled on {date_time.strftime('%Y-%m-%d at %H:%M')}. Room: {classroom if classroom else 'Online'}",
                    notification_type='general'
                )
        except Exception as e:
            print(f"Error sending notifications: {e}")
            
        messages.success(request, f"Remedial session scheduled successfully! Code: {session.code}")
        return redirect('remedial:faculty_dashboard')

    return render(request, 'remedial/schedule_form.html', {
        'courses': courses,
        'classrooms': classrooms,
        'recommendation': recommendation
    })

@login_required
def faculty_dashboard(request):
    """Faculty list of scheduled remedial classes"""
    if request.user.user_type != 'faculty':
        return redirect('dashboard')
    
    faculty = request.user.faculty_profile
    sessions = RemedialSession.objects.filter(faculty=faculty).order_by('-date_time')
    
    return render(request, 'remedial/faculty_dashboard.html', {
        'sessions': sessions
    })

@login_required
def session_detail(request, session_id):
    """Faculty view for attendance records of a specific session"""
    if request.user.user_type != 'faculty':
        return redirect('dashboard')
    
    session = get_object_or_404(RemedialSession, id=session_id, faculty=request.user.faculty_profile)
    attendance = RemedialAttendance.objects.filter(session=session).select_related('student__user')
    
    # AI Rush Prediction
    rush_prediction = predict_class_rush(session)
    
    return render(request, 'remedial/session_detail.html', {
        'session': session,
        'attendance': attendance,
        'rush_prediction': rush_prediction
    })

@login_required
def student_session_list(request):
    """Student view for available remedial sessions"""
    if request.user.user_type != 'student':
        return redirect('dashboard')
    
    # Show all sessions for now, or filter by course if needed
    sessions = RemedialSession.objects.all().order_by('-date_time')
    
    # Get IDs of sessions the student has already attended
    attended_session_ids = RemedialAttendance.objects.filter(student=request.user.student_profile).values_list('session_id', flat=True)
    
    return render(request, 'remedial/student_list.html', {
        'sessions': sessions,
        'attended_session_ids': attended_session_ids
    })

@login_required
def mark_attendance(request):
    """Student view to mark attendance using a code"""
    if request.user.user_type != 'student':
        return redirect('dashboard')
    
    if request.method == 'POST':
        code = request.POST.get('code', '').strip().upper()
        session = RemedialSession.objects.filter(code=code).first()
        
        if not session:
            messages.error(request, "Invalid remedial code.")
            return redirect('remedial:mark_attendance')
        
        # Validate code expiry
        if not session.is_session_active():
            messages.error(request, "This remedial session is not currently active or its code has expired.")
            return redirect('remedial:mark_attendance')
            
        student = request.user.student_profile
        
        # Prevent duplicate attendance
        if RemedialAttendance.objects.filter(session=session, student=student).exists():
            messages.warning(request, "You have already marked attendance for this session.")
        else:
            RemedialAttendance.objects.create(
                session=session,
                student=student
            )
            messages.success(request, f"Attendance marked successfully for {session.course.name}!")
            
        return redirect('remedial:student_list')

    return render(request, 'remedial/mark_attendance.html')

# API Endpoints
def api_create_session(request):
    # Simplified API for the requirement
    if request.method == 'POST' and request.user.is_authenticated and request.user.user_type == 'faculty':
        # ... logic similar to schedule_remedial but returning JSON
        pass
    return JsonResponse({'status': 'not implemented'}, status=501)

def api_submit_attendance(request):
    if request.method == 'POST' and request.user.is_authenticated and request.user.user_type == 'student':
        # ... logic similar to mark_attendance but returning JSON
        pass
    return JsonResponse({'status': 'not implemented'}, status=501)
