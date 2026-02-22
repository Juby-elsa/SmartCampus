from django.urls import path
from . import views

app_name = 'remedial'

urlpatterns = [
    # Faculty views
    path('faculty/dashboard/', views.faculty_dashboard, name='faculty_dashboard'),
    path('faculty/schedule/', views.schedule_remedial, name='schedule_remedial'),
    path('faculty/session/<int:session_id>/', views.session_detail, name='session_detail'),
    
    # Student views
    path('student/sessions/', views.student_session_list, name='student_list'),
    path('student/mark-attendance/', views.mark_attendance, name='mark_attendance'),
    
    # API endpoints (placeholders for now)
    path('api/create-session/', views.api_create_session, name='api_create_session'),
    path('api/submit-attendance/', views.api_submit_attendance, name='api_submit_attendance'),
]
