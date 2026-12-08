from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Case, Count, IntegerField, Value, When
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ComplaintForm, RegisterForm, StatusUpdateForm
from .models import Complaint, Profile, StatusUpdate
from .notifications import notify_citizen
from .services import process_complaint


def get_role(user):
    if user.is_superuser:
        return "admin"
    profile = getattr(user, "profile", None)
    return profile.role if profile else "citizen"


def staff_required(view):
    """Only officers and admins may open the page."""
    @login_required
    def wrapper(request, *args, **kwargs):
        if get_role(request.user) not in ("officer", "admin"):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    wrapper.__name__ = view.__name__
    return wrapper


def staff_complaints(user):
    """Complaints this staff member may see."""
    qs = Complaint.objects.select_related("department", "citizen")
    if get_role(user) == "officer":
        dept = getattr(user.profile, "department", None)
        return qs.filter(department=dept) if dept else qs.none()
    return qs


def home(request):
    return render(request, "home.html")


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        Profile.objects.create(user=user, role="citizen")
        login(request, user)
        messages.success(request, "Account created. You can now file a complaint.")
        return redirect("submit")
    return render(request, "registration/register.html", {"form": form})


@login_required
def submit(request):
    form = ComplaintForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        complaint = form.save(commit=False)
        complaint.citizen = request.user
        complaint.save()
        process_complaint(complaint)
        notify_citizen(complaint, f"We received your complaint and sent it to {complaint.department}.")
        messages.success(request, f"Complaint filed. Your tracking ID is {complaint.tracking_id}.")
        return redirect("detail", pk=complaint.pk)
    return render(request, "complaints/submit.html", {"form": form})


@login_required
def my_complaints(request):
    items = Complaint.objects.filter(citizen=request.user).select_related("department")
    return render(request, "complaints/my_complaints.html", {"items": items})


def track(request):
    tracking_id = request.GET.get("id", "").strip().upper()
    complaint = None
    if tracking_id:
        complaint = Complaint.objects.filter(tracking_id=tracking_id).select_related("department").first()
    return render(request, "complaints/track.html", {"complaint": complaint, "tracking_id": tracking_id})


@login_required
def detail(request, pk):
    complaint = get_object_or_404(Complaint.objects.select_related("department", "citizen"), pk=pk)
    role = get_role(request.user)
    is_owner = complaint.citizen_id == request.user.id
    can_manage = role == "admin" or (
        role == "officer" and complaint.department_id and
        complaint.department_id == getattr(request.user.profile, "department_id", None)
    )
    if not (is_owner or can_manage):
        raise PermissionDenied

    form = None
    if can_manage:
        form = StatusUpdateForm(request.POST or None, request.FILES or None,
                                initial={"status": complaint.status})
        if request.method == "POST" and form.is_valid():
            update = form.save(commit=False)
            update.complaint = complaint
            update.officer = request.user
            update.save()
            complaint.status = update.status
            complaint.save(update_fields=["status"])
            notify_citizen(complaint, f"Status updated to {complaint.get_status_display()}. {update.remark}")
            messages.success(request, "Status updated and citizen notified.")
            return redirect("detail", pk=pk)

    return render(request, "complaints/complaint_detail.html", {
        "complaint": complaint, "form": form, "can_manage": can_manage,
    })


@staff_required
def officer_dashboard(request):
    qs = staff_complaints(request.user).annotate(
        urgency_rank=Case(
            When(urgency="critical", then=Value(0)),
            When(urgency="high", then=Value(1)),
            When(urgency="medium", then=Value(2)),
            default=Value(3),
            output_field=IntegerField(),
        )
    )
    status = request.GET.get("status", "")
    urgency = request.GET.get("urgency", "")
    category = request.GET.get("category", "")
    review = request.GET.get("review", "")
    if status:
        qs = qs.filter(status=status)
    if urgency:
        qs = qs.filter(urgency=urgency)
    if category:
        qs = qs.filter(category=category)
    if review:
        qs = qs.filter(needs_review=True)

    return render(request, "complaints/officer_dashboard.html", {
        "items": qs.order_by("urgency_rank", "-created_at"),
        "status_choices": Complaint.STATUS,
        "urgency_choices": Complaint.URGENCY,
        "filters": {"status": status, "urgency": urgency, "category": category, "review": review},
    })


@staff_required
def analytics(request):
    qs = staff_complaints(request.user)
    by_category = list(qs.values("category").annotate(n=Count("id")).order_by("-n"))
    by_status = list(qs.values("status").annotate(n=Count("id")))
    by_urgency = list(qs.values("urgency").annotate(n=Count("id")))
    by_department = list(qs.values("department__name").annotate(n=Count("id")).order_by("-n"))
    points = [
        {"lat": c.latitude, "lng": c.longitude, "urgency": c.urgency, "category": c.category,
         "id": c.tracking_id}
        for c in qs if c.latitude is not None and c.longitude is not None
    ]
    total = qs.count()
    resolved = qs.filter(status="resolved").count()
    data = {
        "category": by_category, "status": by_status, "urgency": by_urgency,
        "department": by_department, "points": points,
    }
    return render(request, "complaints/analytics.html", {
        "data": data, "total": total, "resolved": resolved,
        "review_count": qs.filter(needs_review=True).count(),
    })