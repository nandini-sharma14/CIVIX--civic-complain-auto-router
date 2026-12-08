from ai_engine.classifier import URGENCY_LEVELS, classify_complaint

from .integrations import get_weather, reverse_geocode
from .models import Department

CONFIDENCE_THRESHOLD = 0.6
RAIN_SENSITIVE = ("drainage", "water_leak", "pothole")


def process_complaint(complaint):
    """AI classification, then address lookup, weather check, and routing."""
    result = classify_complaint(complaint.description)

    complaint.category = result["category"]
    complaint.urgency = result["urgency"]
    complaint.summary = result["summary"][:255]
    complaint.ai_confidence = result["confidence"]
    complaint.ai_reason = result["reason"][:255]
    complaint.ai_source = result["source"]
    complaint.needs_review = result["confidence"] < CONFIDENCE_THRESHOLD

    has_pin = complaint.latitude is not None and complaint.longitude is not None

    # API 2: fill in the address from the map pin
    if has_pin and not complaint.address:
        complaint.address = reverse_geocode(complaint.latitude, complaint.longitude)

    # API 3: raise urgency if it is raining where the problem is
    if has_pin and complaint.category in RAIN_SENSITIVE:
        weather = get_weather(complaint.latitude, complaint.longitude)
        if weather and weather["rain"]:
            index = URGENCY_LEVELS.index(complaint.urgency)
            if index < len(URGENCY_LEVELS) - 1:
                complaint.urgency = URGENCY_LEVELS[index + 1]
            complaint.ai_reason = (
                complaint.ai_reason + f" Urgency raised: {weather['description']} at the location."
            )[:255]

    complaint.department, _ = Department.objects.get_or_create(name=result["department"])
    complaint.status = "assigned"
    complaint.save()
    return complaint