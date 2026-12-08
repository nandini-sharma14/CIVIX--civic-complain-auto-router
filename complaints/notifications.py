from django.conf import settings
from django.core.mail import send_mail


def notify_citizen(complaint, message):
    """Email the citizen. Prints to the terminal while using the console backend."""
    user = complaint.citizen
    if not user.email:
        return
    send_mail(
        subject=f"Complaint {complaint.tracking_id}: {complaint.get_status_display()}",
        message=f"{message}\n\nTracking ID: {complaint.tracking_id}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True,
    )