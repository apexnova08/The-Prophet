import os
import time
from threading import Thread

import requests
from datetime import datetime, timezone
from flask import Flask
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)

def hourly_job():
    now = datetime.now(timezone.utc).isoformat()
    print(f"Hourly job ran at {now}")
    # put your real task here (call an API, send a message, etc.)

def selfPing():
    global latest_data
    now = datetime.now(timezone.utc).isoformat()
    try:
        r = requests.get("https://the-prophet.onrender.com/health", timeout=10)
        r.raise_for_status()  # raises an error for 4xx/5xx responses
        latest_data = {"fetched_at": now, "data": r.json()}
        print(r.text)
    except requests.RequestException as e:
        print(f"Health check failed at {now}: {e}")
    except ValueError:
        print("Response was not valid JSON")

scheduler = BackgroundScheduler()
scheduler.add_job(hourly_job, "interval", hours=1)
scheduler.add_job(selfPing, "interval", minutes=5)
scheduler.start()

@app.get("/")
def home():
    return {"message": "My first live web service!"}

@app.get("/time")
def getTime():
    return {"utc_time": datetime.now(timezone.utc).isoformat()}

@app.get("/health")
def health():
    return {"status": "ok"}