import os
import django
import datetime
import random
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_campus.settings')
django.setup()

from django.contrib.auth import get_user_model
from campus_management.models import Block, Classroom, Course, FacultyProfile, StudentProfile
from attendance.models import AttendanceSession, AttendanceRecord
from food_stall.models import FoodStall, Category, MenuItem, TimeSlot, Order
from notifications.models import Notification

User = get_user_model()

def populate():
    print("Starting Strictly Pure-Veg Data Population...")
    
    # 1. Clear ALL existing food related data
    Order.objects.all().delete()
    MenuItem.objects.all().delete()
    Category.objects.all().delete()
    FoodStall.objects.all().delete()
    TimeSlot.objects.all().delete()

    # 2. Get existing users
    juby_elsa = User.objects.filter(username='juby_elsa').first()
    juby = User.objects.filter(username='juby').first()
    
    if not (juby_elsa and juby):
        print("Required users not found. Run main population first.")
        return

    faculty_profile = FacultyProfile.objects.get(user=juby_elsa)
    student_profile = StudentProfile.objects.get(user=juby)

    # 3. Create Categories (Veg Only)
    cat_main = Category.objects.create(name='Main Course (Veg)')
    cat_snacks = Category.objects.create(name='Pure Veg Snacks')
    cat_drinks = Category.objects.create(name='Beverages')

    # 4. Create Food Stalls (Pure Veg)
    stalls = [
        ("Campus Veggie Delites", "Quick vegetarian snacks and nutritious meals.", 4.5),
        ("Punjab Grill (Pure Veg)", "Authentic North Indian vegetarian delicacies.", 4.8),
        ("LPU Coffee House", "Premium coffee and vegetarian bakery items.", 4.7),
        ("South Indian Express", "Traditional and healthy South Indian food.", 4.6),
    ]

    for name, desc, rating in stalls:
        stall = FoodStall.objects.create(name=name, description=desc, rating=rating)
        
        # Add Menu Items to each stall
        if "Punjab" in name:
            MenuItem.objects.create(stall=stall, name="Shahi Paneer", price=180.00, category=cat_main, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Dal Makhani Special", price=150.00, category=cat_main, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Mixed Veg", price=140.00, category=cat_main, is_vegetarian=True)
        elif "Coffee" in name:
            MenuItem.objects.create(stall=stall, name="Cappuccino", price=90.00, category=cat_drinks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Veg Club Sandwich", price=85.00, category=cat_snacks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Iced Latte", price=110.00, category=cat_drinks, is_vegetarian=True)
        elif "South" in name:
            MenuItem.objects.create(stall=stall, name="Masala Dosa", price=95.00, category=cat_main, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Idli Sambhar", price=75.00, category=cat_snacks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Vada Sambhar", price=75.00, category=cat_snacks, is_vegetarian=True)
        else:
            MenuItem.objects.create(stall=stall, name="Veg Burger", price=70.00, category=cat_snacks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="French Fries", price=60.00, category=cat_snacks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Cold Coffee", price=55.00, category=cat_drinks, is_vegetarian=True)

    # 5. Create Time Slots
    slots = [('09:00', '10:00'), ('12:00', '13:00'), ('13:00', '14:00'), ('17:00', '18:00')]
    for start, end in slots:
        TimeSlot.objects.create(
            start_time=datetime.datetime.strptime(start, '%H:%M').time(),
            end_time=datetime.datetime.strptime(end, '%H:%M').time(),
            max_orders=10
        )

    print("Vegetarian Data Population Complete!")

if __name__ == "__main__":
    populate()
