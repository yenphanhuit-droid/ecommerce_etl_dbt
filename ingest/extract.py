import json
from pathlib import Path

import requests

BASE_URL = "https://dummyjson.com"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

def fetch_resource(resource: str, page_size: int = 100) -> list[dict]:
    """Lấy toàn bộ bản ghi của một resource, đi qua từng trang bằng skip/limit."""
    url = f"{BASE_URL}/{resource}"
    records: list[dict] = []
    skip = 0

    while True:
        resp = requests.get(url, params={"limit": page_size, "skip": skip}, timeout=30)
        resp.raise_for_status()
        payload = resp.json()

        records.extend(payload[resource])
        skip += page_size
        if skip >= payload["total"]:
            break

    return records

def save_raw(resource: str, records: list[dict]) -> Path:
    """Ghi du lieu tho ra file json de giu lai ban goc"""
    RAW_DIR.mkdir(parents = True, exist_ok = True)
    path = RAW_DIR / f"{resource}.json"
    path.write_text(json.dumps(records, ensure_ascii =False, indent=2), encoding="utf-8")
    return path

if __name__ =="__main__":
    for resource in ["products", "carts", "users"]:
        rows = fetch_resource(resource)
        path = save_raw(resource, rows)
        print(f"{resource}: {len(rows)} ban ghi -> {path}")
