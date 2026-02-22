import smtplib
from decouple import Config, RepositoryEnv
from email.mime.text import MIMEText
from pathlib import Path
import ssl
import sys

# Load env
BASE_DIR = Path(__file__).resolve().parent
try:
    env_config = Config(RepositoryEnv(BASE_DIR / '.env'))
except:
    print("Could not load .env file")
    sys.exit(1)

EMAIL_HOST = env_config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = env_config('EMAIL_PORT', default=587, cast=int)
EMAIL_HOST_USER = env_config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = env_config('EMAIL_HOST_PASSWORD', default='')

print(f"Testing SMTP with:")
print(f"Host: {EMAIL_HOST}:{EMAIL_PORT}")
print(f"User: {EMAIL_HOST_USER}")
print(f"Pass: {'*' * len(EMAIL_HOST_PASSWORD)}")

try:
    # Create connection
    print("Connecting...")
    context = ssl.create_default_context()
    server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
    server.set_debuglevel(1)
    
    print("Starting TLS...")
    server.starttls(context=context)
    
    print("Logging in...")
    server.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
    
    print("Logged in successfully!")
    
    # Send email
    msg = MIMEText("This is a test email from the debug script.")
    msg['Subject'] = "SMTP Debug Test"
    msg['From'] = EMAIL_HOST_USER
    msg['To'] = EMAIL_HOST_USER
    
    print("Sending mail...")
    server.send_message(msg)
    print("Mail sent successfully!")
    
    server.quit()
    
except smtplib.SMTPAuthenticationError:
    print("\n[ERROR] Authentication Failed! Your password was rejected by Gmail.")
    print("Likely cause: You are using your Login Password instead of an App Password.")
except Exception as e:
    print(f"\n[ERROR] {e}")
