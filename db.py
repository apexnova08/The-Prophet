from dotenv import load_dotenv
load_dotenv()

import os
import firebase_admin
from firebase_admin import credentials, db

KEY_PATH = "/etc/secrets/prophetdbkey.json"
if not os.path.exists(KEY_PATH):
    KEY_PATH = "prophetdbkey.json"

cred = credentials.Certificate(KEY_PATH)
firebase_admin.initialize_app(cred, {"databaseURL": os.environ["FIREBASE_DB_URL"]})

print("Connected to database.")

def add(path, value):
    db.reference(f"/{path}").set(value)

def get(path):
    return db.reference(f"/{path}").get()

def edit(path, changes):
    db.reference(f"/{path}").update(changes)

def delete(path):
    db.reference(f"/{path}").delete()