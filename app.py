import os
import threading
import time
from threading import Thread
import requests
from datetime import datetime, timezone
from flask import Flask, redirect, send_from_directory
from apscheduler.schedulers.background import BackgroundScheduler
import funcsnshit as fns
import eve

print(f"[{os.getpid()}] app.py imported (parent {os.getppid()})")

app = Flask(__name__)

shipsData = None

def hour00():
    if eve.isESIServerUp():
        eve.updatePrices()

def hour30():
    global shipsData
    if eve.isESIServerUp() and not eve.isUpdated():
        try:
            eve.update()
        except Exception as e:
            print(f"update() crashed: {e!r}")
        with eve.lock:
            shipsData = dict(eve.shipsDict)
        print(f"Cached {len(eve.shipsDict)} ships")



def keepAlive():
    try:
        r = requests.get("https://the-prophet.onrender.com/health", timeout=10)
        r.raise_for_status()  # raises an error for 4xx/5xx responses
        print(r.json())
    except requests.RequestException as e:
        print(f"Ping failed: {e}")



_started = False
_start_lock = threading.Lock()

def refresh():
    """ESI update, runs in the background once at startup."""
    global shipsData
    if eve.isESIServerUp():
        try:
            eve.update()
        except Exception as e:
            print(f"update() crashed: {e!r}")
        with eve.lock:
            shipsData = dict(eve.shipsDict or {})
        print(f"[{os.getpid()}] Cached {len(shipsData)} ships")

def start():
    global _started, shipsData
    with _start_lock:
        if _started:
            return
        _started = True
        eve.init()
        shipsData = dict(eve.shipsDict or {})        # data is available right away
        print(f"[{os.getpid()}] Loaded {len(shipsData)} ships from database")

        scheduler = BackgroundScheduler()
        scheduler.add_job(hour00, "cron", minute=0)
        scheduler.add_job(hour30, "cron", minute=30)
        scheduler.add_job(refresh)                    # once at startup
        scheduler.add_job(keepAlive, "interval", minutes=5)
        scheduler.start()

@app.before_request
def ensure_started():
    start()




@app.get("/")
def home():
    return redirect("https://www.youtube.com/watch?v=dQw4w9WgXcQ")

@app.get("/shipsdata")
def getShipData():
    print(f"[{os.getpid()}] request sees {len(shipsData or {})} ships")
    data = shipsData
    return dict(data) if data else {"message": "No data yet, try again in a few minutes"}

@app.get("/greennoder")
def greenNode():
    return send_from_directory(
        app.root_path,
        "greennoder.html"
    )

@app.get("/health")
def health():
    return {"status": "ok"}


# Allows other domains to fetch data
@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp