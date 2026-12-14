import requests
from threading import RLock

eveVersion = "0"
pricesDict = {}
shipsDict = {}
lock = RLock()   # re-entrant, because update() calls updatePrices()

CATEGORY_ID = "6"  # Ship category
BASE = "https://esi.evetech.net/latest"

def getStatus():
    return fetchData(f"{BASE}/status")

def isServerUp():
    return getStatus() is not None

def isUpdated():
    status = getStatus()
    if status is None:
        return True   # can't tell, so skip this run
    return status["server_version"] == eveVersion

def updatePrices():
    with lock:
        prices = fetchData(f"{BASE}/markets/prices")
        if prices is None:
            return False
        for price in prices:
            pricesDict[price["type_id"]] = price
        for ship, info in shipsDict.items():
            info["price"] = pricesDict.get(ship, {}).get("average_price", 0)
        return True

def update():
    global eveVersion
    with lock:
        status = getStatus()
        if status is None:
            return None
        if status["server_version"] == eveVersion:
            return shipsDict   # another run already finished this

        if not updatePrices():
            return None

        category = fetchData(f"{BASE}/universe/categories/{CATEGORY_ID}")
        if category is None:
            return None

        ships = []
        for group in category["groups"]:
            g = fetchData(f"{BASE}/universe/groups/{group}")
            if g is None:
                return None   # incomplete, retry next run
            ships.extend(g["types"])

        for ship in ships:
            if ship in pricesDict and ship not in shipsDict:
                raw = fetchData(f"{BASE}/universe/types/{ship}")
                if raw is None:
                    return None   # already-added ships are kept for the retry
                shipsDict[ship] = {
                    "id": ship,
                    "name": raw["name"],
                    "group": raw["group_id"],
                    "price": pricesDict[ship].get("average_price", 0),
                }

        eveVersion = status["server_version"]   # only saved when everything succeeded
        return shipsDict

def fetchData(url):
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError) as e:
        print(f"Failed getting data from '{url}'\nError: {e}")
        return None