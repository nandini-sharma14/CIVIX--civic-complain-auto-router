import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from ai_engine.classifier import CATEGORIES
from complaints.models import Complaint, Department, Profile

CENTER = (22.7196, 75.8577)  # Indore
SAMPLES = [
    ("pothole", "high", "Large pothole near the school gate, children at risk"),
    ("pothole", "medium", "Road is cracked near the market, two-wheelers slipping"),
    ("garbage", "medium", "Garbage not collected in our lane for 5 days"),
    ("garbage", "low", "Overflowing dustbin near the park"),
    ("water_leak", "high", "Main water pipe burst, water flowing on the road since morning"),
    ("water_leak", "medium", "No water supply in our colony for 3 days"),
    ("streetlight", "medium", "Street light near the park is not working, very dark at night"),
    ("streetlight", "high", "Live wire hanging from a pole near the bus stop"),
    ("drainage", "high", "Open drain overflowing onto the road near the hospital"),
    ("drainage", "medium", "Waterlogging after every rain on the main street"),
    ("other", "low", "Stray cattle blocking the lane every evening"),
    ("pothole", "critical", "Open manhole without cover on the busy road"),
]


class Command(BaseCommand):
    help = "Create departments, demo users and sample complaints"

    def handle(self, *args, **options):
        depts = {}
        for name in CATEGORIES.values():
            depts[name], _ = Department.objects.get_or_create(name=name)

        def make_user(username, role, dept=None, **extra):
            user, created = User.objects.get_or_create(
                username=username, defaults={"email": f"{username}@example.com", **extra})
            if created:
                user.set_password("demo12345")
                user.save()
            Profile.objects.update_or_create(user=user, defaults={"role": role, "department": dept})
            return user

        citizen = make_user("citizen1", "citizen")
        make_user("roads_officer", "officer", depts["Roads Department"])
        make_user("sanitation_officer", "officer", depts["Sanitation Department"])
        make_user("commissioner", "admin", is_staff=True)

        if not Complaint.objects.exists():
            statuses = ["assigned", "assigned", "in_progress", "resolved"]
            for category, urgency, text in SAMPLES:
                Complaint.objects.create(
                    citizen=citizen, description=text, category=category, urgency=urgency,
                    summary=text[:120], ai_confidence=round(random.uniform(0.55, 0.97), 2),
                    ai_reason="Seeded demo data.", ai_source="llm",
                    needs_review=random.random() < 0.15,
                    department=depts[CATEGORIES[category]],
                    status=random.choice(statuses),
                    latitude=CENTER[0] + random.uniform(-0.03, 0.03),
                    longitude=CENTER[1] + random.uniform(-0.03, 0.03),
                    address="Demo location",
                )
        self.stdout.write(self.style.SUCCESS("Demo data ready. Password for demo users: demo12345"))
