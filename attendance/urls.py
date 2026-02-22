from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'courses', views.CourseViewSet, basename='course')
router.register(r'sessions', views.AttendanceSessionViewSet, basename='session')
router.register(r'records', views.AttendanceRecordViewSet, basename='record')

urlpatterns = [
    # API routes
    path('api/', include(router.urls)),

    # Web routes
    path('mark/<int:course_id>/', views.mark_attendance_web, name='mark_attendance'),
    path('mark/', views.mark_attendance_web, name='mark_attendance_select'),
    path('student/', views.student_attendance_view, name='student_attendance'),
    path('face-recognition/', views.face_recognition_attendance_view, name='face_recognition_attendance'),
    path('dashboard/', views.attendance_dashboard, name='attendance_dashboard'),
    path('remedial/schedule/', views.schedule_remedial_class, name='schedule_remedial'),
    path('remedial/mark/', views.mark_remedial_attendance, name='mark_remedial_attendance'),
    path('remedial/report/', views.remedial_attendance_report, name='remedial_report'),
]
