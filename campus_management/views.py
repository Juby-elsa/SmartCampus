from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Avg, Sum
from .models import Block, Classroom
from attendance.models import Course, AttendanceSession

@login_required
def resource_dashboard(request):
    blocks = Block.objects.all()
    classrooms = Classroom.objects.all()
    
    # 1. Capacity Utilization
    # Calculate utilization based on enrolled students vs classroom capacity for ongoing/scheduled sessions
    total_capacity = sum(c.capacity for c in classrooms)
    
    classroom_stats = []
    for classroom in classrooms:
        # Find courses or sessions assigned to this room
        # For demo, let's assume utilization is (average enrollment in sessions here) / capacity
        avg_enrollment = AttendanceSession.objects.filter(room=classroom).aggregate(avg=Avg('course__students__id'))['avg'] or 0
        utilization = (avg_enrollment / classroom.capacity * 100) if classroom.capacity > 0 else 0
        
        classroom_stats.append({
            'classroom': classroom,
            'utilization': round(utilization, 1),
            'session_count': classroom.sessions.count()
        })

    # 2. Workload Distribution
    # Calculate faculty workload (credits/sessions)
    from accounts.models import Faculty
    faculty_stats = []
    faculties = Faculty.objects.all()
    for faculty in faculties:
        total_credits = Course.objects.filter(faculty=faculty).aggregate(sum=Sum('credits'))['sum'] or 0
        session_count = AttendanceSession.objects.filter(faculty=faculty).count()
        
        faculty_stats.append({
            'faculty': faculty,
            'total_credits': total_credits,
            'session_count': session_count,
            'workload_score': (total_credits * 2) + session_count # Simple heuristic
        })

    # 3. Parameter Estimations
    from accounts.models import Student, Faculty
    total_students = Student.objects.filter(is_active=True).distinct().count()
    total_faculty = Faculty.objects.count()
    total_courses = Course.objects.filter(is_active=True).count()
    
    student_faculty_ratio = round(total_students / total_faculty, 1) if total_faculty > 0 else 0
    avg_class_size = round(total_students / total_courses, 1) if total_courses > 0 else 0
    
    parameter_estimations = {
        'student_faculty_ratio': student_faculty_ratio,
        'avg_class_size': avg_class_size,
        'total_enrollment': total_students,
        'total_faculty': total_faculty
    }

    return render(request, 'campus_management/resource_dashboard.html', {
        'blocks': blocks,
        'classroom_stats': classroom_stats,
        'faculty_stats': faculty_stats,
        'total_capacity': total_capacity,
        'params': parameter_estimations
    })
