from django.contrib import admin

from .models import Complaint, Department, Profile, StatusUpdate

admin.site.register(Department)
admin.site.register(Profile)
admin.site.register(StatusUpdate)


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ("tracking_id", "category", "urgency", "department", "status", "needs_review", "created_at")
    list_filter = ("category", "urgency", "status", "department", "needs_review")
    search_fields = ("tracking_id", "description")