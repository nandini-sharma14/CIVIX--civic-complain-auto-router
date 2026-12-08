import os

import requests


def get_weather(lat, lng):
    """Current weather at the complaint location, or None if unavailable."""
    key = os.getenv("OPENWEATHER_KEY")
    if not key or lat is None or lng is None:
        return None
    try:
        r = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"lat": lat, "lon": lng, "appid": key, "units": "metric"},
            timeout=8,
        )
        r.raise_for_status()
        data = r.json()
        main = data["weather"][0]["main"]
        return {
            "description": data["weather"][0]["description"],
            "temp": data["main"]["temp"],
            "rain": main in ("Rain", "Drizzle", "Thunderstorm"),
        }
    except Exception:
        return None


def reverse_geocode(lat, lng):
    """Street address for a map pin using OpenStreetMap Nominatim, or ''."""
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"format": "jsonv2", "lat": lat, "lon": lng},
            headers={"User-Agent": "civic-complaint-router/1.0 (student project)"},
            timeout=8,
        )
        r.raise_for_status()
        return r.json().get("display_name", "")[:255]
    except Exception:
        return ""