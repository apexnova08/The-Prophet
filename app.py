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

shipsData = None

#eve.init()
#eve.updatePrices()
#ships_cache["data"] = dict(eve.shipsDict)

def init():
    global shipsData
    eve.init()
    shipsData = dict(eve.shipsDict or {})
    print(f"[{os.getpid()}] Loaded {len(shipsData)} ships from database")

    if eve.isESIServerUp():
        try:
            eve.update()
        except Exception as e:
            print(f"update() crashed: {e!r}")
        shipsData = dict(eve.shipsDict or {})
        print(f"[{os.getpid()}] Cached {len(shipsData)} ships")
    else:
        print("ESI unreachable at startup")

def hour00():
    if eve.isESIServerUp():
        eve.updatePrices()

def hour30():
    if eve.isESIServerUp() and not eve.isUpdated():
        try:
            eve.update()
        except Exception as e:
            print(f"update() crashed: {e!r}")
        global shipsData
        shipsData = dict(eve.shipsDict)
        print(f"Cached {len(eve.shipsDict)} ships")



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
scheduler.add_job(init)                       # once at startup
scheduler.add_job(keepAlive, "interval", minutes=10)
scheduler.start()

@app.get("/")
def home():
    return {"message": "My first live web service!"}

@app.get("/shipsdata")
def getShipData():
    print(shipsData)
    data = shipsData
    return dict(data) if data else {"message": "No data yet, try again in a few minutes"}

@app.get("/health")
def health():
    return {"status": "ok"}