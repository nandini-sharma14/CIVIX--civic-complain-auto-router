import uuid

from django.conf import settings
from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    email = models.EmailField(blank=True)

    def __str__(self):
        return self.name


class Profile(models.Model):
    ROLES = [("citizen", "Citizen"), ("officer", "Officer"), ("admin", "Admin")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLES, default="citizen")
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Complaint(models.Model):
    STATUS = [
        ("submitted", "Submitted"),
        ("assigned", "Assigned"),
        ("in_progress", "In progress"),
        ("resolved", "Resolved"),
    ]
    URGENCY = [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")]

    tracking_id = models.CharField(max_length=12, unique=True, editable=False)
    citizen = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    description = models.TextField()
    image = models.ImageField(upload_to="complaints/", blank=True, null=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)

    # Filled by the AI engine
    category = models.CharField(max_length=50, blank=True)
    urgency = models.CharField(max_length=10, choices=URGENCY, default="medium")
    summary = models.CharField(max_length=255, blank=True)
    ai_confidence = models.FloatField(default=0.0)
    ai_reason = models.CharField(max_length=255, blank=True)
    ai_source = models.CharField(max_length=10, blank=True)
    needs_review = models.BooleanField(default=False)

    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=15, choices=STATUS, default="submitted")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.tracking_id:
            self.tracking_id = "CMP" + uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.tracking_id


class StatusUpdate(models.Model):
    complaint = models.ForeignKey(Complaint, related_name="updates", on_delete=models.CASCADE)
    status = models.CharField(max_length=15, choices=Complaint.STATUS)
    remark = models.TextField(blank=True)
    after_photo = models.ImageField(upload_to="after/", blank=True, null=True)
    officer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]