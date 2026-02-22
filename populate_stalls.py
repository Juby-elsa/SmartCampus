import os
import django
import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_campus.settings')
django.setup()

from accounts.models import Student, Faculty
from food_stall.models import FoodStall, Category, MenuItem, TimeSlot, Order

def populate():
    print("Populating Smart Food Stalls...")
    
    # Clear existing
    Order.objects.all().delete()
    MenuItem.objects.all().delete()
    Category.objects.all().delete()
    FoodStall.objects.all().delete()
    TimeSlot.objects.all().delete()

    # Create Categories (No "Veg" in name as requested)
    cat_main = Category.objects.create(name='Main Course')
    cat_snacks = Category.objects.create(name='Snacks')
    cat_drinks = Category.objects.create(name='Beverages')

    # Create Real Stalls
    stalls_data = [
        ("Campus Cravings", "Your go-to spot for quick bites and refreshing drinks.", 4.5),
        ("The Punjabi Junction", "Authentic North Indian flavors and hearty meals.", 4.8),
        ("Bean & Brew", "Premium coffee, sandwiches and bakery treats.", 4.7),
        ("Dosa Delight", "Fresh and crisp South Indian delicacies.", 4.6),
    ]

    for name, desc, rating in stalls_data:
        stall = FoodStall.objects.create(name=name, description=desc, rating=rating)
        
        if "Punjabi" in name:
            MenuItem.objects.create(stall=stall, name="Shahi Paneer", price=180.00, category=cat_main, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Dal Makhani Special", price=150.00, category=cat_main, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Stuffed Kulcha", price=60.00, category=cat_snacks, is_vegetarian=True)
        elif "Bean" in name:
            MenuItem.objects.create(stall=stall, name="Cappuccino", price=95.00, category=cat_drinks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Cheese Sandwich", price=85.00, category=cat_snacks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Chocolate Muffin", price=70.00, category=cat_snacks, is_vegetarian=True)
        elif "Dosa" in name:
            MenuItem.objects.create(stall=stall, name="Masala Dosa", price=90.00, category=cat_main, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Idli Sambhar (2pc)", price=70.00, category=cat_snacks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Filter Coffee", price=40.00, category=cat_drinks, is_vegetarian=True)
        else:
            MenuItem.objects.create(stall=stall, name="Veg Cheese Burger", price=99.00, category=cat_main, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Peri Peri Fries", price=80.00, category=cat_snacks, is_vegetarian=True)
            MenuItem.objects.create(stall=stall, name="Cold Coffee", price=60.00, category=cat_drinks, is_vegetarian=True)

    # Time Slots
    slots = [('09:00', '10:00'), ('12:00', '13:00'), ('13:00', '14:00'), ('17:00', '18:00')]
    for start, end in slots:
        TimeSlot.objects.create(
            start_time=datetime.datetime.strptime(start, '%H:%M').time(),
            end_time=datetime.datetime.strptime(end, '%H:%M').time(),
            max_orders=20
        )

    print("Data Population Successful!")

if __name__ == "__main__":
    populate()
