"""
AI engine: classifies a citizen complaint into a category, department,
urgency level and a one-line summary.

Flow:
  1. Ask the LLM for structured JSON.
  2. Validate and clean the answer.
  3. If the LLM fails for any reason, use the keyword fallback.
  4. Apply a rule-based urgency boost (safety words) on LLM results.
"""
import json
import os

import requests

# category -> department (names must match Department rows)
CATEGORIES = {
    "pothole": "Roads Department",
    "garbage": "Sanitation Department",
    "water_leak": "Water Supply Department",
    "streetlight": "Electricity Department",
    "drainage": "Drainage Department",
    "other": "General Administration",
}

URGENCY_LEVELS = ["low", "medium", "high", "critical"]

KEYWORDS = {
    "pothole": ["pothole", "road", "crack", "gadda", "gaddha", "sadak", "सड़क", "गड्ढा"],
    "garbage": ["garbage", "waste", "trash", "kachra", "dump", "कूड़ा", "कचरा"],
    "water_leak": ["water", "leak", "pipe", "pani", "supply", "पानी", "पाइप"],
    "streetlight": ["streetlight", "light", "lamp", "dark", "bijli", "pole", "बिजली", "बत्ती"],
    "drainage": ["drain", "sewer", "overflow", "naali", "nali", "waterlogging", "नाली"],
}

URGENT_WORDS = [
    "accident", "child", "children", "school", "hospital", "injury", "injured",
    "danger", "dangerous", "urgent", "emergency", "fire", "electric shock",
    "बच्चे", "स्कूल", "अस्पताल", "दुर्घटना", "खतरा",
]

PROMPT = """You are a municipal complaint classifier for an Indian city.
Read the citizen complaint (it may be in English, Hindi or mixed) and reply
with ONLY a JSON object. No markdown, no extra text.

Format:
{{"category": one of {cats},
  "urgency": one of ["low", "medium", "high", "critical"],
  "summary": "one line English summary, max 20 words",
  "confidence": a number between 0 and 1,
  "reason": "one short sentence explaining the category and urgency"}}

Urgency guide:
- critical: immediate danger to life (open manhole, live wire, major accident risk)
- high: affects many people or vulnerable people (near school or hospital), or unresolved for many days
- medium: a real problem but no immediate danger
- low: minor inconvenience

Complaint: {text}"""


def call_llm(prompt):
    """Send the prompt to the chosen provider and return the reply text."""
    provider = os.getenv("LLM_PROVIDER", "gemini")

    if provider == "gemini":
        model = os.getenv("GEMINI_MODEL", "")
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={
                "x-goog-api-key": os.getenv("GEMINI_API_KEY", ""),
                "content-type": "application/json",
            },
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
            },
            timeout=60,
        )
        response.raise_for_status()
        return response.json()["candidates"][0]["content"]["parts"][0]["text"]

    response = requests.post(
        os.getenv("LLM_API_URL", "https://api.anthropic.com/v1/messages"),
        headers={
            "x-api-key": os.getenv("LLM_API_KEY", ""),
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": os.getenv("LLM_MODEL", ""),
            "max_tokens": 300,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=15,
    )
    response.raise_for_status()
    return response.json()["content"][0]["text"]


def _clean_llm_result(data):
    """Make sure the LLM output has valid values, whatever it returned."""
    category = str(data.get("category", "other")).strip().lower()
    if category not in CATEGORIES:
        category = "other"

    urgency = str(data.get("urgency", "medium")).strip().lower()
    if urgency not in URGENCY_LEVELS:
        urgency = "medium"

    try:
        confidence = float(data.get("confidence", 0.5))
    except (TypeError, ValueError):
        confidence = 0.5
    confidence = max(0.0, min(1.0, confidence))

    return {
        "category": category,
        "urgency": urgency,
        "summary": str(data.get("summary", ""))[:255],
        "confidence": confidence,
        "reason": str(data.get("reason", ""))[:255],
    }


def fallback_classify(text):
    """Keyword-based classifier. Works offline, used when the API fails."""
    t = text.lower()

    best_category, best_hits = "other", 0
    for category, words in KEYWORDS.items():
        hits = sum(1 for w in words if w in t)
        if hits > best_hits:
            best_category, best_hits = category, hits

    urgent_hits = sum(1 for w in URGENT_WORDS if w in t)
    if urgent_hits >= 3:
        urgency = "critical"
    elif urgent_hits == 2:
        urgency = "high"
    elif urgent_hits == 1:
        urgency = "medium"
    else:
        urgency = "low"

    return {
        "category": best_category,
        "urgency": urgency,
        "summary": text.strip()[:100],
        "confidence": 0.5 if best_hits >= 2 else 0.4 if best_hits == 1 else 0.2,
        "reason": f"Keyword match ({best_hits} hits); AI unavailable, used rule-based fallback.",
    }


def boost_urgency(result, text):
    """Raise urgency one level if safety words (school, hospital...) appear."""
    t = text.lower()
    if any(w in t for w in URGENT_WORDS):
        index = URGENCY_LEVELS.index(result["urgency"])
        if index < len(URGENCY_LEVELS) - 1:
            result["urgency"] = URGENCY_LEVELS[index + 1]
            result["reason"] += " Urgency raised due to safety-related words."
    return result


def classify_complaint(text):
    """
    Main function used by the rest of the project.

    Returns a dict with:
      category, department, urgency, summary, confidence, reason, source
    where source is "llm" or "fallback".
    """
    text = (text or "").strip()
    if not text:
        result = fallback_classify("")
        result["source"] = "fallback"
    else:
        try:
            raw = call_llm(PROMPT.format(cats=list(CATEGORIES), text=text))
            raw = raw.replace("```json", "").replace("```", "").strip()
            result = _clean_llm_result(json.loads(raw))
            result["source"] = "llm"
        except Exception:
            result = fallback_classify(text)
            result["source"] = "fallback"

    if result["source"] == "llm":
        result = boost_urgency(result, text)

    result["department"] = CATEGORIES[result["category"]]
    return result