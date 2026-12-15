import os
import time
from threading import Thread
import requests
from datetime import datetime, timezone
from flask import Flask
from apscheduler.schedulers.background import BackgroundScheduler
import funcsnshit as fns
import eve

app = Flask(__name__)

ships_cache = {}

eve.init()
#eve.updatePrices()
#ships_cache["data"] = dict(eve.shipsDict)

def hour00():
    if eve.isESIServerUp():
        eve.updatePrices()

def hour30():
    if eve.isESIServerUp() and not eve.isUpdated():
        data = eve.update()
        if data is not None:
            ships_cache["data"] = dict(data)   # copy, so the route reads a stable dict
            print(f"Cached {len(data)} ships")



def keepAlive():
    try:
        r = requests.get("https://the-prophet.onrender.com/health", timeout=10)
        r.raise_for_status()  # raises an error for 4xx/5xx responses
        print(r.json())
    except requests.RequestException as e:
        print(f"Ping failed: {e}")

scheduler = BackgroundScheduler()
scheduler.add_job(hour00, "cron", minute=0)
scheduler.add_job(hour30, "cron", minute=30)
scheduler.add_job(hour30)                       # once at startup
scheduler.add_job(keepAlive, "interval", minutes=5)
scheduler.start()

@app.get("/")
def home():
    return {"message": "My first live web service!"}

@app.get("/shipsdata")
def getShipData():
    data = ships_cache.get("data")
    return dict(data) if data else {"message": "No data yet, try again in a few minutes"}

@app.get("/health")
def health():
    return {"status": "ok"}