"""
Quick test script to check if attendance dashboard view works
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_campus.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth import get_user_model
from attendance.views import attendance_dashboard
from accounts.models import Faculty

# Create a test request
factory = RequestFactory()
User = get_user_model()

# Try to get a faculty user
try:
    user = User.objects.filter(user_type='faculty').first()
    if not user:
        print("❌ No faculty user found. Please create a faculty user first.")
    else:
        # Check if faculty profile exists
        try:
            faculty = user.faculty_profile
            print(f"✅ Found faculty user: {user.username}")
            
            # Create a GET request
            request = factory.get('/attendance/dashboard/')
            request.user = user
            
            # Try to call the view
            try:
                response = attendance_dashboard(request)
                print(f"✅ View executed successfully!")
                print(f"   Status code: {response.status_code}")
                if response.status_code == 200:
                    print("✅ Dashboard view is working correctly!")
                else:
                    print(f"⚠️  Unexpected status code: {response.status_code}")
            except Exception as e:
                print(f"❌ Error calling view: {e}")
                import traceback
                traceback.print_exc()
                
        except Faculty.DoesNotExist:
            print(f"❌ User {user.username} has no faculty profile")
            
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
