"""
Script to verify all required packages are installed correctly
"""
import sys

def check_package(package_name, import_name=None):
    """Check if a package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"[OK] {package_name} - Installed")
        return True
    except ImportError as e:
        print(f"[MISSING] {package_name} - Not installed")
        print(f"   Error: {str(e)}")
        return False

def main():
    print("=" * 60)
    print("Smart Campus Management System - Installation Verification")
    print("=" * 60)
    print(f"Python Version: {sys.version}")
    print(f"Python Executable: {sys.executable}")
    print("=" * 60)
    print()
    
    packages = [
        ("Django", "django"),
        ("Django REST Framework", "rest_framework"),
        ("Django CORS Headers", "corsheaders"),
        ("Django Filter", "django_filters"),
        ("Pillow", "PIL"),
        ("NumPy", "numpy"),
        ("OpenCV", "cv2"),
        ("Python Decouple", "decouple"),
        ("Django Channels", "channels"),
        ("Celery", "celery"),
        ("Redis", "redis"),
    ]
    
    # Try face-recognition separately as it might fail
    face_recognition_ok = check_package("face-recognition", "face_recognition")
    
    print()
    print("Core Packages:")
    print("-" * 60)
    results = []
    for name, import_name in packages:
        results.append(check_package(name, import_name))
    
    print()
    print("=" * 60)
    
    if all(results) and face_recognition_ok:
        print("[SUCCESS] All packages are installed correctly!")
        print()
        print("Next steps:")
        print("1. Create .env file: copy .env.example .env")
        print("2. Run migrations: python manage.py migrate")
        print("3. Create superuser: python manage.py createsuperuser")
        print("4. Run server: python manage.py runserver")
    else:
        print("[ERROR] Some packages are missing!")
        print()
        print("To fix:")
        print("1. Activate virtual environment:")
        print("   venv\\Scripts\\activate  # Windows")
        print("2. Install missing packages:")
        print("   pip install -r requirements.txt")
        if not face_recognition_ok:
            print("3. For face-recognition on Windows:")
            print("   pip install cmake")
            print("   pip install dlib")
            print("   pip install face-recognition")
    
    print("=" * 60)

if __name__ == "__main__":
    main()

