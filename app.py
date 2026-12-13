import os
import time
from threading import Thread

import requests
from datetime import datetime, timezone
from flask import Flask

app = Flask(__name__)

@app.get("/")
def home():
    return {"message": "My first live web service!"}

@app.get("/time")
def time():
    return {"utc_time": datetime.now(timezone.utc).isoformat()}

@app.get("/health")
def health():
    return {"status": "ok"}

def self_ping():
    url = os.environ.get("RENDER_EXTERNAL_URL")  # Render sets this automatically
    if not url:
        return  # running locally, nothing to ping
    while True:
        time.sleep(600)  # every 10 minutes
        try:
            r = requests.get(f"{url}/health", timeout=10)
            print(f"Self-ping: {r.status_code}")
        except requests.RequestException as e:
            print(f"Self-ping failed: {e}")

Thread(target=self_ping, daemon=True).start()