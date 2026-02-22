import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_campus.settings')
django.setup()

from accounts.models import Student, Faculty, User
from attendance.models import Course

def initialize_dashboard_data():
    print("--- Initializing Smart Campus Data ---")
    
    # 1. Ensure we have at least one faculty and one student
    faculty_profiles = Faculty.objects.all()
    student_profiles = Student.objects.all()

    if not faculty_profiles.exists():
        print("No Faculty found. Please sign up as a Faculty first.")
        return
    
    if not student_profiles.exists():
        print("No Students found. Please sign up as a Student first.")
        return

    # 2. Create/Update Sample Course
    # We'll create one course for EVERY faculty member so they all see something
    for faculty in faculty_profiles:
        course_code = f"CS-{faculty.employee_id}"
        course, created = Course.objects.get_or_create(
            code=course_code,
            defaults={
                "name": f"Core Science ({faculty.user.first_name})",
                "faculty": faculty,
                "credits": 4
            }
        )
        if created:
            print(f"Created Course {course_code} for {faculty.user.username}")
        else:
            course.faculty = faculty
            course.save()
            print(f"Verified Course {course_code} for {faculty.user.username}")

        # 3. Assign ALL students to this course for demo purposes
        for student in student_profiles:
            student.course = course
            student.save()
            print(f"  -> Linked Student {student.user.username} to {course_code}")

    print("\nSUCCESS: All faculty now have courses, and all students are enrolled.")
    print("Refresh your dashboard now!")

if __name__ == "__main__":
    initialize_dashboard_data()
