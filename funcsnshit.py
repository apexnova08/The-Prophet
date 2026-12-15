import requests


def fetchData(url):
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError) as e:
        print(f"Failed getting data from '{url}'\nError: {e}")
        return None