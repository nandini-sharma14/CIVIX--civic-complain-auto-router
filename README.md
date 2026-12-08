# Civic Complaint Auto-Router

A Django web app where citizens file civic complaints (English or Hindi, optional photo, map pin) and an AI engine automatically classifies them, sets urgency, and routes them to the right department.

## Features

- AI classification: category, department, urgency, one-line summary, confidence score and reason (Google Gemini)
- Keyword-based fallback classifier if the AI API fails
- Low-confidence results (below 0.6) are flagged **Needs review** for a human
- Address auto-filled from the map pin (OpenStreetMap Nominatim)
- Urgency raised one level when it is raining at the location (OpenWeatherMap, optional)
- Tracking ID and email notification for each complaint (printed in the terminal during development)
- Role-based access: Citizen, Officer, Admin (commissioner)
- Analytics charts and complaint heatmap (Leaflet + OpenStreetMap, no key needed)

## Roles

| Role | Can do |
| --- | --- |
| Citizen | File complaints, see own complaints, track by ID |
| Officer | See and update complaints of their own department |
| Admin (commissioner) | See everything, analytics, heatmap |

## APIs used (all free)

| API | Purpose | Key needed |
| --- | --- | --- |
| Google Gemini | Classification, urgency, summary | Yes (Google AI Studio) |
| OpenStreetMap Nominatim | Address from map pin | No |
| OpenWeatherMap | Rain-based urgency boost | Optional |

If any API fails, the app keeps working: the keyword classifier replaces Gemini, the address stays blank, and the weather boost is skipped.

## Tech stack

Python, Django, SQLite, Pillow, requests, python-dotenv, Leaflet, Chart.js-style charts (static/js/charts.js)

## Project structure

```
civic-complaint-router/
  manage.py
  .env                (secrets, never commit)
  requirements.txt
  civic/              settings, urls, wsgi, asgi
  complaints/         models, views, forms, services, integrations, notifications, management commands
  ai_engine/          classifier.py, tests.py
  templates/
  static/             css/style.css, js/map_picker.js, js/charts.js
  media/              uploaded photos (auto-created)
```

## Setup (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project root (no quotes, no spaces around `=`):

```
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key
GEMINI_MODEL=your_model_id_from_AI_Studio
OPENWEATHER_KEY=
DJANGO_SECRET_KEY=any-long-random-string
DEBUG=True
```

Then run, one at a time:

```powershell
python manage.py makemigrations complaints
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py check_apis
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Demo logins (password: `demo12345`)

- `citizen1` (citizen)
- `roads_officer`, `sanitation_officer` (officers)
- `commissioner` (admin)

## Tests

```powershell
python manage.py test ai_engine
```

## Future scope

Duplicate complaint detection, SLA escalation, SMS alerts, image-based issue detection, Google Maps upgrade.

## Notes

- Never commit `.env`, `venv/` or `db.sqlite3`.
- Free-tier limits and model names change; check the provider's site.