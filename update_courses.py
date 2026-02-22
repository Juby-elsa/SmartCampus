"""
Script to update courses with realistic LPU course codes and names
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_campus.settings')
django.setup()

from attendance.models import Course
from accounts.models import Faculty

# Realistic LPU courses for different departments
REALISTIC_COURSES = [
    # Computer Science & Engineering
    {'code': 'CSE101', 'name': 'Introduction to Programming', 'credits': 4, 'semester': 1},
    {'code': 'CSE201', 'name': 'Data Structures and Algorithms', 'credits': 4, 'semester': 3},
    {'code': 'CSE301', 'name': 'Database Management Systems', 'credits': 4, 'semester': 5},
    {'code': 'CSE302', 'name': 'Operating Systems', 'credits': 4, 'semester': 5},
    {'code': 'CSE401', 'name': 'Machine Learning', 'credits': 4, 'semester': 7},
    {'code': 'CSE402', 'name': 'Cloud Computing', 'credits': 3, 'semester': 7},
    
    # Information Technology
    {'code': 'IT201', 'name': 'Web Technologies', 'credits': 4, 'semester': 3},
    {'code': 'IT301', 'name': 'Software Engineering', 'credits': 4, 'semester': 5},
    {'code': 'IT302', 'name': 'Computer Networks', 'credits': 4, 'semester': 5},
    
    # Electronics & Communication
    {'code': 'ECE201', 'name': 'Digital Electronics', 'credits': 4, 'semester': 3},
    {'code': 'ECE301', 'name': 'Microprocessors and Microcontrollers', 'credits': 4, 'semester': 5},
    
    # Mathematics & General
    {'code': 'MTH101', 'name': 'Engineering Mathematics I', 'credits': 4, 'semester': 1},
    {'code': 'MTH102', 'name': 'Engineering Mathematics II', 'credits': 4, 'semester': 2},
    {'code': 'PHY101', 'name': 'Engineering Physics', 'credits': 3, 'semester': 1},
    {'code': 'ENG101', 'name': 'Technical Communication', 'credits': 3, 'semester': 1},
]

def update_courses():
    """Update existing courses with realistic data"""
    courses = Course.objects.all()
    
    if not courses.exists():
        print("❌ No courses found in database")
        return
    
    print(f"📚 Found {courses.count()} courses to update\n")
    
    # Get faculty users
    faculty_users = Faculty.objects.all()
    if not faculty_users.exists():
        print("⚠️  No faculty users found. Courses will not have faculty assigned.")
    
    updated_count = 0
    for idx, course in enumerate(courses):
        # Get a realistic course from the list (cycle through if more courses than templates)
        course_data = REALISTIC_COURSES[idx % len(REALISTIC_COURSES)]
        
        old_code = course.code
        old_name = course.name
        
        # Update course with realistic data
        course.code = course_data['code']
        course.name = course_data['name']
        course.credits = course_data['credits']
        course.semester = course_data['semester']
        
        # Assign faculty if available
        if faculty_users.exists():
            course.faculty = faculty_users[idx % faculty_users.count()]
        
        course.save()
        
        print(f"✅ Updated: {old_code} → {course.code}")
        print(f"   Name: {old_name} → {course.name}")
        print(f"   Credits: {course.credits} | Semester: {course.semester}")
        if course.faculty:
            print(f"   Faculty: {course.faculty.user.get_full_name()}")
        print()
        
        updated_count += 1
    
    print(f"\n🎉 Successfully updated {updated_count} courses!")
    print("\n📋 Current courses in database:")
    for course in Course.objects.all():
        print(f"   • {course.code} - {course.name} ({course.credits} credits)")

def create_sample_courses():
    """Create sample courses if none exist"""
    if Course.objects.exists():
        print("Courses already exist. Use update_courses() to update them.")
        return
    
    faculty_users = Faculty.objects.all()
    if not faculty_users.exists():
        print("❌ No faculty users found. Please create faculty users first.")
        return
    
    print("📚 Creating sample courses...\n")
    
    for idx, course_data in enumerate(REALISTIC_COURSES[:5]):  # Create first 5 courses
        course = Course.objects.create(
            code=course_data['code'],
            name=course_data['name'],
            credits=course_data['credits'],
            semester=course_data['semester'],
            faculty=faculty_users[idx % faculty_users.count()],
            is_active=True
        )
        print(f"✅ Created: {course.code} - {course.name}")
    
    print(f"\n🎉 Successfully created {Course.objects.count()} courses!")

if __name__ == '__main__':
    print("=" * 60)
    print("🔧 LPU Course Data Update Script")
    print("=" * 60)
    print()
    
    try:
        update_courses()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
