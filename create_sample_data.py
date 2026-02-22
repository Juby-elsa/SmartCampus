import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_campus.settings')
django.setup()

from accounts.models import Student, Faculty
from attendance.models import Course

def create_sample_data():
    faculty = Faculty.objects.first()
    student = Student.objects.first()

    if not faculty or not student:
        print("Error: Need at least one Faculty and one Student in the DB. Please sign up first.")
        return

    # Create Sample Course
    course, created = Course.objects.get_or_create(
        code="CS101",
        defaults={
            "name": "Introduction to Computer Science",
            "faculty": faculty,
            "credits": 4
        }
    )
    
    if created:
        print(f"Created Course: {course}")
    else:
        # Ensure faculty is assigned
        course.faculty = faculty
        course.save()
        print(f"Updated Course: {course}")

    # Assign Student to Course (ForeignKey on Student model)
    student.course = course
    student.save()
    print(f"Assigned Student {student.user.get_full_name()} to {course}")
    
    print("\nSample data ready! Now check your Faculty Dashboard.")

if __name__ == "__main__":
    create_sample_data()
