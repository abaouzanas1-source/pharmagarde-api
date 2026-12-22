"""Send normal requests and some bad ones, to have something to see in Grafana.

Usage: python scripts/traffic.py [seconds]
"""
import json
import random
import sys
import time
from collections import Counter
from urllib import error, request

# Not "localhost": Windows tries IPv6 first and loses 2 seconds on every call.
API = "http://127.0.0.1:8000"
DISTRICTS = ["talborjt", "dakhla", "hay-mohammadi"]


def call(path: str, body: dict | None = None) -> int:
    data = json.dumps(body).encode() if body else None
    req = request.Request(API + path, data, {"Content-Type": "application/json"})
    try:
        with request.urlopen(req, timeout=5) as response:
            return response.status
    except error.HTTPError as err:
        return err.code


def one_request() -> int:
    kind = random.random()
    if kind < 0.65:
        return call(f"/pharmacies/on-duty?district={random.choice(DISTRICTS)}")
    if kind < 0.85:
        return call("/pharmacies")
    if kind < 0.93:
        return call("/pharmacies/on-duty?district=paris")  # 404
    reason = random.choice(["closed", "wrong_phone", "wrong_address"])
    return call("/reports", {"pharmacy_id": random.randint(1, 7), "reason": reason})


if __name__ == "__main__":
    seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    end = time.time() + seconds
    results = Counter()
    while time.time() < end:
        results[one_request()] += 1
        time.sleep(random.uniform(0.05, 0.25))
    print("Answers by status:", dict(sorted(results.items())))
