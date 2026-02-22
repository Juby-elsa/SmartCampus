from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model

from .models import Student, Faculty
from attendance.models import Course, AttendanceRecord
from django.db.models import Count, Q
from .serializers import UserSerializer, StudentSerializer, FacultySerializer

User = get_user_model()

from .forms import SignUpForm

# =========================
# AUTH (WEB VIEWS)
# =========================

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create associated profile based on user_type
            if user.user_type == 'student':
                # Use username as default enrollment number
                Student.objects.create(user=user, enrollment_number=user.username)
            elif user.user_type == 'faculty':
                # Use username as default employee id
                Faculty.objects.create(user=user, employee_id=user.username, department="General")
            
            # Send Welcome Email
            if user.email:
                from notifications.utils import send_notification_email
                subject = "Welcome to Smart LPU Campus!"
                message = f"Hi {user.first_name},\n\nWelcome to Smart LPU Campus! Your account has been successfully created.\n\nBest Regards,\nSmart Campus Team"
                send_notification_email(subject, message, user.email)
            
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignUpForm()
    
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    error = None

    if request.method == "POST":
        username_or_email = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username_or_email, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            error = "Invalid credentials"

    return render(request, "accounts/login.html", {"error": error})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    user = request.user

    if user.user_type == 'faculty':
        try:
            faculty = user.faculty_profile
            courses = Course.objects.filter(faculty=faculty, is_active=True).prefetch_related('students')
            return render(request, 'accounts/faculty_dashboard.html', {'courses': courses})
        except Faculty.DoesNotExist:
            return redirect('login')

    if user.user_type == 'student':
        try:
            student = user.student_profile
            # Get attendance summary per course
            attendance_summary = AttendanceRecord.objects.filter(student=student)\
                .values('session__course__name', 'session__course__code')\
                .annotate(
                    total=Count('id'),
                    present=Count('id', filter=Q(status='present'))
                )
            
            for item in attendance_summary:
                if item['total'] > 0:
                    item['percentage'] = (item['present'] / item['total']) * 100
                else:
                    item['percentage'] = 0

            return render(request, 'accounts/student_dashboard.html', {
                'summary': attendance_summary
            })
        except Student.DoesNotExist:
            return redirect('login')

    return redirect('/admin/')


# =========================
# API VIEWSETS
# =========================

class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related('user', 'course').all()
    serializer_class = StudentSerializer
    filterset_fields = ['course', 'semester', 'is_active']
    search_fields = [
        'enrollment_number',
        'user__username',
        'user__first_name',
        'user__last_name'
    ]

    @action(detail=False, methods=['get'])
    def by_course(self, request):
        course_id = request.query_params.get('course_id')
        if not course_id:
            return Response(
                {'error': 'course_id parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        students = self.queryset.filter(course_id=course_id, is_active=True)
        serializer = self.get_serializer(students, many=True)
        return Response(serializer.data)


class FacultyViewSet(viewsets.ModelViewSet):
    queryset = Faculty.objects.select_related('user').all()
    serializer_class = FacultySerializer
    filterset_fields = ['department', 'is_active']
    search_fields = [
        'employee_id',
        'user__username',
        'user__first_name',
        'user__last_name'
    ]
