@echo off
echo ========================================
echo Smart Campus - Installation Fix Script
echo ========================================
echo.

REM Check if venv exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created!
) else (
    echo Virtual environment already exists.
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing/Updating requirements...
pip install -r requirements.txt

echo.
echo Verifying installation...
python verify_installation.py

echo.
echo ========================================
echo Installation complete!
echo ========================================
echo.
echo Next steps:
echo 1. Activate venv: venv\Scripts\activate
echo 2. Create .env: copy .env.example .env
echo 3. Run migrations: python manage.py migrate
echo 4. Create superuser: python manage.py createsuperuser
echo 5. Run server: python manage.py runserver
echo.
pause

