#!/usr/bin/env python3
"""Download ALPR camera points that volunteers have mapped in OpenStreetMap
around Greendale, Indiana, and save them as data/cameras.csv.

Data (c) OpenStreetMap contributors, licensed under the ODbL.
https://www.openstreetmap.org/copyright

The public OSM API only returns small areas at a time, so the search box is
cut into small tiles. Uses only the Python standard library.

Usage:
    python3 scripts/fetch_osm_cameras.py            # writes data/cameras.csv
"""
import csv
import json
import time
import urllib.request
from pathlib import Path

# Search box: roughly Greendale + Lawrenceburg + nearby Dearborn County roads
WEST, EAST, SOUTH, NORTH = -84.93, -84.77, 39.04, 39.19
TILE = 0.03  # degrees; keeps each request under the API's 50,000-node limit
OUT = Path(__file__).resolve().parent.parent / "data" / "cameras.csv"
UA = "greendale-flock-watch/1.0 (community project; GitHub: Bigo47025)"

FIELDS = ["osm_id", "lat", "lon", "vendor", "operator", "kind",
          "zone", "direction", "last_edited", "osm_url"]


def frange(start, stop, step):
    x = start
    while x < stop:
        yield x, min(x + step, stop)
        x += step


def fetch_tile(west, south, east, north):
    url = ("https://api.openstreetmap.org/api/0.6/map.json"
           f"?bbox={west:.4f},{south:.4f},{east:.4f},{north:.4f}")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                return json.load(resp)
        except Exception as err:  # network hiccup: wait and retry
            print("retrying after error:", err)
            time.sleep(2)
    raise RuntimeError("could not download " + url)


def is_alpr(tags):
    return (tags.get("man_made") == "surveillance"
            and tags.get("surveillance:type") == "ALPR")


def main():
    found = {}
    for west, east in frange(WEST, EAST, TILE):
        for south, north in frange(SOUTH, NORTH, TILE):
            data = fetch_tile(west, south, east, north)
            for el in data["elements"]:
                if el["type"] == "node" and is_alpr(el.get("tags", {})):
                    found[el["id"]] = el
            time.sleep(0.5)  # be polite to the OSM servers

    rows = []
    for el in sorted(found.values(), key=lambda e: e["id"]):
        t = el["tags"]
        rows.append({
            "osm_id": el["id"],
            "lat": el["lat"],
            "lon": el["lon"],
            "vendor": t.get("manufacturer", "unknown"),
            "operator": t.get("operator", ""),
            "kind": t.get("surveillance", ""),
            "zone": t.get("surveillance:zone", ""),
            "direction": t.get("direction") or t.get("camera:direction", ""),
            "last_edited": el.get("timestamp", "")[:10],
            "osm_url": f"https://www.openstreetmap.org/node/{el['id']}",
        })

    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} cameras to {OUT}")


if __name__ == "__main__":
    main()
