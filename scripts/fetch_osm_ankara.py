"""
Fetch real-life OpenStreetMap geospatial datasets for Ankara, Turkey
via the Overpass API for GMT 352 Final Project (Ankara GreenAccess GIS).

Datasets fetched (EPSG:4326 WGS84):
1. Urban Green & Open Public Spaces (parks, gardens, playgrounds, recreation grounds)
2. Public Transit Stops (bus stops, metro/rail stations, tram/Ankaray stops)
3. Neighborhoods / Administrative Places (mahalle / suburb / quarter / neighbourhood)
"""

import json
import os
import time
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

# Central metropolitan Ankara bounding box (south, west, north, east)
ANKARA_BBOX = "39.82,32.62,40.03,32.98"


def query_overpass(query_str: str, label: str, timeout: int = 60) -> dict:
    headers = {"User-Agent": "GMT352-Hacettepe-Ankara-GreenAccess-GIS/1.0 (student academic project)"}
    last_err = None
    for url in OVERPASS_ENDPOINTS:
        for attempt in range(2):
            try:
                print(f"[{label}] Querying {url} (attempt {attempt + 1}) ...")
                resp = requests.post(
                    url,
                    data={"data": query_str},
                    headers=headers,
                    timeout=timeout,
                )
                resp.raise_for_status()
                text = resp.text.strip()
                if not text or not text.startswith("{"):
                    raise ValueError(f"Non-JSON response ({len(text)} chars): {text[:120]}")
                data = resp.json()
                count = len(data.get("elements", []))
                print(f"[{label}] Success: {count} elements received.")
                return data
            except Exception as exc:
                print(f"[{label}] Failed on {url}: {exc}")
                last_err = exc
                time.sleep(3)
    raise RuntimeError(f"All Overpass endpoints failed for {label}: {last_err}")


def main():
    # 1. Green / Open Public Spaces (lightweight center + bounding box)
    green_query = f"""
    [out:json][timeout:45];
    (
      way["leisure"="park"]["name"]({ANKARA_BBOX});
      way["leisure"="garden"]["name"]({ANKARA_BBOX});
      way["leisure"="playground"]["name"]({ANKARA_BBOX});
      way["leisure"="recreation_ground"]["name"]({ANKARA_BBOX});
      way["leisure"="nature_reserve"]["name"]({ANKARA_BBOX});
    );
    out center bb qt;
    """

    # 2. Public Transit Stops (bus stops, metro/subway stations, rail/tram)
    transit_query = f"""
    [out:json][timeout:45];
    (
      node["highway"="bus_stop"]["name"]({ANKARA_BBOX});
      node["railway"="station"]["name"]({ANKARA_BBOX});
      node["railway"="subway_entrance"]["name"]({ANKARA_BBOX});
      node["railway"="tram_stop"]["name"]({ANKARA_BBOX});
    );
    out body qt;
    """

    # 3. Ankara Neighborhoods (admin_level=8 mahalleler + place=neighbourhood/suburb/quarter)
    neighborhood_query = f"""
    [out:json][timeout:45];
    (
      relation["boundary"="administrative"]["admin_level"="8"]["name"]({ANKARA_BBOX});
      node["place"="neighbourhood"]["name"]({ANKARA_BBOX});
      node["place"="suburb"]["name"]({ANKARA_BBOX});
      node["place"="quarter"]["name"]({ANKARA_BBOX});
    );
    out center bb qt;
    """

    datasets = [
        ("osm_ankara_green_spaces.json", green_query, "GreenSpaces"),
        ("osm_ankara_transit_stops.json", transit_query, "TransitStops"),
        ("osm_ankara_neighborhoods.json", neighborhood_query, "Neighborhoods"),
    ]

    for fname, q, label in datasets:
        out_path = os.path.join(RAW_DIR, fname)
        if os.path.exists(out_path) and os.path.getsize(out_path) > 5000:
            print(f"[{label}] Already exists ({os.path.getsize(out_path)} bytes), skipping.")
            continue
        data = query_overpass(q, label)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Saved -> {out_path}")
        time.sleep(2)


if __name__ == "__main__":
    main()
