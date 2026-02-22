import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_campus.settings')
django.setup()

from accounts.models import User, Faculty
from attendance.models import Course

print("--- USERS ---")
for u in User.objects.all():
    print(f"User: {u.username}, ID: {u.id}, Is Faculty: {u.user_type == 'faculty'}")

print("\n--- FACULTIES ---")
for f in Faculty.objects.all():
    print(f"Faculty: {f.user.username}, Employee ID: {f.employee_id}, PK: {f.pk}, User ID: {f.user_id}")

print("\n--- COURSES ---")
for c in Course.objects.all():
    print(f"Course: {c.code}, Faculty ID: {c.faculty_id}, Faculty Obj: {c.faculty}")
