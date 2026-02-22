from django.core.mail import send_mail
from django.conf import settings

def send_notification_email(subject, message, recipient_list):
    """
    Send email notification using the configured backend.
    """
    if not isinstance(recipient_list, list):
        recipient_list = [recipient_list]
        
    try:
        from_email = getattr(settings, 'EMAIL_HOST_USER', 'noreply@smartcampus.com')
        send_mail(
            subject,
            message,
            from_email,
            recipient_list,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False
