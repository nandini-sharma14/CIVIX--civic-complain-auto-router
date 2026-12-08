"""Run from the project root: python test_models.py
Times a tiny request on several Gemini models and prints the results."""
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GEMINI_API_KEY", "").strip()

MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
]

for m in MODELS:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
    body = {"contents": [{"parts": [{"text": "Say ready"}]}]}
    start = time.time()
    try:
        r = requests.post(url, json=body, headers={"x-goog-api-key": key}, timeout=30)
        secs = round(time.time() - start, 1)
        print(f"{m:28} HTTP {r.status_code}  {secs}s  {r.text[:70]!r}")
    except Exception as e:
        secs = round(time.time() - start, 1)
        print(f"{m:28} FAILED  {secs}s  {type(e).__name__}")