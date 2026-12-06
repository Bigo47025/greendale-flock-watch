#!/usr/bin/env python3
"""Turn a CSV of camera locations into the GeoJSON file the map reads.

The CSV needs at least two columns named `lat` and `lon`. Every other column
is carried over as a property, so the map popups can show it.

Usage:
    python3 scripts/csv_to_geojson.py                      # data/cameras.csv -> data/cameras.geojson
    python3 scripts/csv_to_geojson.py in.csv out.geojson   # your own files

Only the Python standard library is needed.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def row_to_feature(row):
    lat, lon = float(row.pop("lat")), float(row.pop("lon"))
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError(f"coordinates out of range: {lat}, {lon}")
    props = {k: v for k, v in row.items() if v not in ("", None)}
    # GeoJSON order is [longitude, latitude]
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": props,
    }


def convert(src, dst):
    with open(src, newline="", encoding="utf-8") as f:
        features = [row_to_feature(dict(r)) for r in csv.DictReader(f)]
    collection = {"type": "FeatureCollection", "features": features}
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(collection, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return len(features)


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "cameras.csv"
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data" / "cameras.geojson"
    print(f"wrote {convert(src, dst)} points to {dst}")
