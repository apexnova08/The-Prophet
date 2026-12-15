from threading import RLock
import funcsnshit as fns
import db

eveVersion = "0"
pricesDict = {}
groupsDict = {}
shipsDict = {}
lock = RLock()   # re-entrant, because update() calls updatePrices()

CATEGORY_ID = "6"  # Ship category
BASE = "https://esi.evetech.net/latest"

def init():
    global eveVersion
    global groupsDict
    global shipsDict
    eveVersion = db.get("info/version")
    groupsDict = db.get("groupsdata")
    shipsDict = db.get("shipsdata")
    print("Retrieved data from database.")

def getESIStatus():
    return fns.fetchData(f"{BASE}/status")

def isESIServerUp():
    return getESIStatus() is not None

def isUpdated():
    status = getESIStatus()
    if status is None:
        return True   # cant tell, skip
    return status["server_version"] == eveVersion

def updatePrices():
    with lock:
        prices = fns.fetchData(f"{BASE}/markets/prices")
        if prices is None:
            return False
        for price in prices:
            pricesDict[price["type_id"]] = price
        for ship, info in shipsDict.items():
            info["price"] = pricesDict.get(int(ship), {}).get("average_price", 0)
        return True

def update():
    with lock:
        global eveVersion
        status = getESIStatus()
        if status is None:
            return None

        if not updatePrices():
            return None
        
        if status["server_version"] == eveVersion:
            return shipsDict   # another run already finished this

        category = fns.fetchData(f"{BASE}/universe/categories/{CATEGORY_ID}")
        if category is None:
            return None

        ships = []
        for group in category["groups"]:
            g = fns.fetchData(f"{BASE}/universe/groups/{group}")
            if g is None:
                return None   # incomplete, retry next run
            ships.extend(g["types"])
            if str(group) not in groupsDict:
                groupsDict[str(group)] = g["name"]
                db.add(f"groupsdata/{str(group)}", g["name"])

        for ship in ships:
            if ship in pricesDict and str(ship) not in shipsDict:
                s = fns.fetchData(f"{BASE}/universe/types/{ship}")
                if s is None:
                    return None   # already-added ships are kept for the retry
                shipsDict[str(ship)] = {
                    "id": ship,
                    "name": s["name"],
                    "groupId": s["group_id"],
                    "group": groupsDict[str(s["group_id"])] ,
                    "price": pricesDict[ship].get("average_price", 0),
                }
                db.add(f"shipsdata/{str(ship)}", shipsDict[str(ship)])

        eveVersion = status["server_version"]
        db.add("info/version", eveVersion)
        return shipsDict