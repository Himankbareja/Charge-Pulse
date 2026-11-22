import json
from pathlib import Path

import requests

from config import OPENCHARGEMAP_API_KEY

CACHE_PATH = Path(__file__).resolve().parent.parent / "data" / "stations_raw.json"
API_URL = "https://api.openchargemap.io/v3/poi/"


def fetch_stations(country_code: str = "IN", max_results: int = 500, use_cache: bool = True) -> list[dict]:
    if use_cache and CACHE_PATH.exists():
        return json.loads(CACHE_PATH.read_text())

    params = {
        "output": "json",
        "countrycode": country_code,
        "maxresults": max_results,
        "compact": "true",
        "verbose": "false",
    }
    if OPENCHARGEMAP_API_KEY:
        params["key"] = OPENCHARGEMAP_API_KEY

    resp = requests.get(API_URL, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(data))
    return data


def normalize_stations(raw: list[dict]) -> list[dict]:
    stations = []
    seen_ids = set()
    for poi in raw:
        addr = poi.get("AddressInfo") or {}
        lat, lon = addr.get("Latitude"), addr.get("Longitude")
        if lat is None or lon is None or poi.get("ID") in seen_ids:
            continue
        seen_ids.add(poi["ID"])

        connections = poi.get("Connections") or []
        connector_types = sorted({
            (c.get("ConnectionType") or {}).get("Title") or "Unknown"
            for c in connections
        })
        num_connectors = sum((c.get("Quantity") or 1) for c in connections) or 1
        operator = (poi.get("OperatorInfo") or {}).get("Title") or "Unknown"

        stations.append({
            "station_id": poi["ID"],
            "name": addr.get("Title") or f"Station {poi['ID']}",
            "latitude": lat,
            "longitude": lon,
            "city": addr.get("Town"),
            "state": (addr.get("StateOrProvince") or "").strip() or None,
            "operator": operator,
            "connector_types": ", ".join(connector_types) if connector_types else "Unknown",
            "num_connectors": num_connectors,
        })
    return stations


def get_stations(country_code: str = "IN", max_results: int = 500, use_cache: bool = True) -> list[dict]:
    raw = fetch_stations(country_code=country_code, max_results=max_results, use_cache=use_cache)
    return normalize_stations(raw)
