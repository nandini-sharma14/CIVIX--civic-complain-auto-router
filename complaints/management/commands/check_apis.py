"""Run with: python manage.py check_apis

Tests each external API directly and prints OK, FAIL or SKIP.
Reads keys from the .env file in the project root.
"""
import os

import requests
from django.conf import settings
from django.core.management.base import BaseCommand

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(settings.BASE_DIR, ".env"))
except Exception:
    pass


LAT, LON = 22.7196, 75.8577


class Command(BaseCommand):
    help = "Check that the Gemini, Nominatim and OpenWeatherMap APIs work."

    def line(self, status, name, detail=""):
        text = f"[{status}] {name} {detail}".strip()
        if status == "OK":
            self.stdout.write(self.style.SUCCESS(text))
        elif status == "FAIL":
            self.stdout.write(self.style.ERROR(text))
        else:
            self.stdout.write(self.style.WARNING(text))

    def handle(self, *args, **options):
        self.check_gemini()
        self.check_nominatim()
        self.check_weather()

    def check_gemini(self):
        key = os.getenv("GEMINI_API_KEY", "").strip()
        model = os.getenv("GEMINI_MODEL", "").strip()
        if not key or not model:
            self.line("SKIP", "Gemini", "- GEMINI_API_KEY or GEMINI_MODEL missing in .env")
            return
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        body = {"contents": [{"parts": [{"text": "Reply with the single word: ready"}]}]}
        try:
            r = requests.post(url, json=body, headers={"x-goog-api-key": key}, timeout=60)
            if r.status_code == 200:
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                self.line("OK", "Gemini", f"- model replied: {text[:40]}")
            else:
                self.line("FAIL", "Gemini", f"- HTTP {r.status_code}: {r.text[:200]}")
        except Exception as e:
            self.line("FAIL", "Gemini", f"- {e}")

    def check_nominatim(self):
        try:
            r = requests.get(
                "https://nominatim.openstreetmap.org/reverse",
                params={"lat": LAT, "lon": LON, "format": "json"},
                headers={"User-Agent": "civic-complaint-router/1.0"},
                timeout=15,
            )
            if r.status_code == 200 and r.json().get("display_name"):
                self.line("OK", "Nominatim", f"- {r.json()['display_name'][:60]}")
            else:
                self.line("FAIL", "Nominatim", f"- HTTP {r.status_code}: {r.text[:200]}")
        except Exception as e:
            self.line("FAIL", "Nominatim", f"- {e}")

    def check_weather(self):
        key = os.getenv("OPENWEATHER_KEY", "").strip()
        if not key:
            self.line("SKIP", "OpenWeatherMap", "- OPENWEATHER_KEY not set (optional)")
            return
        try:
            r = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"lat": LAT, "lon": LON, "appid": key},
                timeout=15,
            )
            if r.status_code == 200:
                desc = r.json()["weather"][0]["description"]
                self.line("OK", "OpenWeatherMap", f"- {desc}")
            else:
                self.line("FAIL", "OpenWeatherMap", f"- HTTP {r.status_code}: {r.text[:200]}")
        except Exception as e:
            self.line("FAIL", "OpenWeatherMap", f"- {e}")