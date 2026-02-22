import os
import django
import datetime
import random
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_campus.settings')
django.setup()

from accounts.models import User, Student, Faculty
from attendance.models import Course, AttendanceSession, AttendanceRecord
from campus_management.models import Block, Classroom
from food_stall.models import FoodStall, MenuItem, Category, TimeSlot, Order, OrderItem
from notifications.models import Notification

def create_user(username, email, password, user_type, first_name, last_name):
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            'email': email,
            'user_type': user_type,
            'first_name': first_name,
            'last_name': last_name
        }
    )
    if created:
        user.set_password(password)
        user.save()
    else:
        # Update user type just in case
        user.user_type = user_type
        user.save()
    return user

def populate():
    print("Starting clean data population...")

    # 1. Purge data to ensure a clean state
    AttendanceRecord.objects.all().delete()
    AttendanceSession.objects.all().delete()
    Notification.objects.all().delete()
    Course.objects.all().delete()
    
    # Keep only target users
    User.objects.exclude(username__in=['juby', 'juby_elsa']).delete()

    # 2. Create Blocks and Classrooms
    blocks = []
    for i in range(1, 4):
        block, _ = Block.objects.get_or_create(
            name=f"Block {30+i}",
            defaults={'description': f"Academic block for Engineering and Sciences.", 'total_floors': 5}
        )
        blocks.append(block)

    classrooms = []
    room_types = ['lecture', 'lab', 'seminar']
    for block in blocks:
        for floor in range(1, 4):
            for room in range(1, 6):
                classroom, _ = Classroom.objects.get_or_create(
                    block=block,
                    room_number=f"{floor}0{room}",
                    defaults={
                        'floor': floor,
                        'capacity': random.choice([40, 60, 100]),
                        'room_type': random.choice(room_types),
                        'has_projector': True,
                        'has_ac': random.choice([True, False])
                    }
                )
                classrooms.append(classroom)

    # 3. Create Faculty and Students
    # Faculty: juby_elsa
    faculty_user = create_user('juby_elsa', 'faculty@lpu.in', 'password123', 'faculty', 'Juby', 'Elsa')
    faculty_profile, _ = Faculty.objects.get_or_create(
        user=faculty_user,
        defaults={'employee_id': 'F1001', 'department': 'CSE', 'designation': 'Assistant Professor'}
    )

    # Student: juby
    student_user = create_user('juby', 'student@lpu.in', 'password123', 'student', 'Juby', 'Student')
    student_profile, _ = Student.objects.get_or_create(
        user=student_user,
        defaults={
            'enrollment_number': '12001', 
            'semester': 2,
            'parent_name': 'Juby Parent',
            'parent_email': 'parent@example.com',
            'parent_phone': '+919876543210'
        }
    )
    students = [student_profile]

    # Add 9 more students for variety
    for i in range(2, 11):
        std_user = create_user(f'student{i}', f'student{i}@lpu.in', 'password123', 'student', f'Student_{i}', 'LPU')
        std_profile, _ = Student.objects.get_or_create(
            user=std_user,
            defaults={
                'enrollment_number': f'1200{i}', 
                'semester': 2,
                'parent_name': f'Parent of Student_{i}',
                'parent_email': f'parent{i}@example.com',
                'parent_phone': f'+91987654321{i % 10}'
            }
        )
        students.append(std_profile)

    # 4. Create Courses
    courses = []
    course_list = [
        ('CSE101', 'Introduction to Programming', 4),
        ('MTH201', 'Discrete Mathematics', 3),
        ('PHY102', 'Applied Physics', 4),
    ]
    for code, name, credits in course_list:
        course, _ = Course.objects.get_or_create(
            code=code,
            defaults={'name': name, 'faculty': faculty_profile, 'credits': credits}
        )
        courses.append(course)

    # Assign primary student (juby) to course
    student_profile.course = courses[0]
    student_profile.save()

    # 5. Create Food Stall Data
    cat_veg, _ = Category.objects.get_or_create(name='Main Course')
    cat_snacks, _ = Category.objects.get_or_create(name='Evening Snacks')
    cat_drinks, _ = Category.objects.get_or_create(name='Beverages')

    # Stall 1: Campus Express (Veg)
    stall1, _ = FoodStall.objects.get_or_create(
        name="Campus Express",
        defaults={'description': "Quick vegetarian snacks and meals.", 'rating': 4.5}
    )
    MenuItem.objects.get_or_create(stall=stall1, name="Paneer Burger", defaults={'price': 89.00, 'category': cat_snacks, 'is_vegetarian': True})
    MenuItem.objects.get_or_create(stall=stall1, name="Veg Cheese Grill", defaults={'price': 70.00, 'category': cat_snacks, 'is_vegetarian': True})
    MenuItem.objects.get_or_create(stall=stall1, name="Cold Coffee", defaults={'price': 60.00, 'category': cat_drinks, 'is_vegetarian': True})

    # Stall 2: Punjabi Treat (Veg)
    stall2, _ = FoodStall.objects.get_or_create(
        name="Punjabi Treat",
        defaults={'description': "Authentic North Indian vegetarian flavors.", 'rating': 4.8}
    )
    MenuItem.objects.get_or_create(stall=stall2, name="Butter Paneer", defaults={'price': 180.00, 'category': cat_veg, 'is_vegetarian': True})
    MenuItem.objects.get_or_create(stall=stall2, name="Dal Makhani", defaults={'price': 150.00, 'category': cat_veg, 'is_vegetarian': True})
    MenuItem.objects.get_or_create(stall=stall2, name="Shahi Paneer", defaults={'price': 190.00, 'category': cat_veg, 'is_vegetarian': True})

    # Stall 3: LPU Cafe (Veg)
    stall3, _ = FoodStall.objects.get_or_create(
        name="LPU Cafe",
        defaults={'description': "Premium coffee and beverages.", 'rating': 4.7}
    )
    MenuItem.objects.get_or_create(stall=stall3, name="Cappuccino", defaults={'price': 95.00, 'category': cat_drinks, 'is_vegetarian': True})
    MenuItem.objects.get_or_create(stall=stall3, name="Veg Sandwich", defaults={'price': 75.00, 'category': cat_snacks, 'is_vegetarian': True})
    MenuItem.objects.get_or_create(stall=stall3, name="Iced Tea", defaults={'price': 55.00, 'category': cat_drinks, 'is_vegetarian': True})

    # Stall 4: South Spice (Veg)
    stall4, _ = FoodStall.objects.get_or_create(
        name="South Spice",
        defaults={'description': "Exquisite South Indian vegetarian delicacies.", 'rating': 4.6}
    )
    MenuItem.objects.get_or_create(stall=stall4, name="Masala Dosa", defaults={'price': 90.00, 'category': cat_veg, 'is_vegetarian': True})
    MenuItem.objects.get_or_create(stall=stall4, name="Idli Sambhar", defaults={'price': 70.00, 'category': cat_veg, 'is_vegetarian': True})
    MenuItem.objects.get_or_create(stall=stall4, name="Vada Pav (Veg)", defaults={'price': 40.00, 'category': cat_snacks, 'is_vegetarian': True})

    # 6. Create Time Slots
    slots = [
        ('09:00:00', '10:00:00'),
        ('12:00:00', '13:00:00'),
        ('13:00:00', '14:00:00'),
        ('17:00:00', '18:00:00'),
    ]
    for start, end in slots:
        TimeSlot.objects.get_or_create(
            start_time=datetime.datetime.strptime(start, '%H:%M:%S').time(),
            end_time=datetime.datetime.strptime(end, '%H:%M:%S').time(),
            defaults={'max_orders': 5}
        )

    # 7. Create historical attendance
    today = timezone.now().date()
    for i in range(1, 6):
        prev_date = today - datetime.timedelta(days=i)
        start_time = datetime.time(9 + (i % 3), 0)
        session = AttendanceSession.objects.create(
            course=courses[0],
            faculty=faculty_profile,
            date=prev_date,
            start_time=start_time,
            status='completed',
            room=classrooms[0]
        )
        for student in students:
            AttendanceRecord.objects.create(
                session=session,
                student=student,
                status='present' if random.random() > 0.1 else 'absent',
                marked_via='manual'
            )

    print("Data population complete!")

if __name__ == "__main__":
    populate()
