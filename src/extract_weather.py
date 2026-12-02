import json
import time
from pathlib import Path

import requests

from config import END, REGIONS, START

URL = "https://archive-api.open-meteo.com/v1/archive"
HOURLY_VARS = "temperature_2m,relative_humidity_2m"
RAW_DIR = Path("data/raw/weather")

# EIA uses hours ("2026-08-01T00"); Open-Meteo uses days ("2026-08-01").
# Taking the date part of END makes the weather cover EIA's last hour (see notes).
START_DATE = START[:10]
END_DATE = END[:10]


def fetch_weather(lat: float, lon: float, start_date: str, end_date: str) -> dict:
    """Get hourly weather for one location. One call, no paging needed."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": HOURLY_VARS,
        "timezone": "GMT",  # match EIA's UTC
    }
    response = requests.get(URL, params=params, timeout=60)
    response.raise_for_status()
    return response.json()  # the whole response: data + metadata


def raw_path(region: str, start_date: str, end_date: str) -> Path:
    """File path for one region's raw weather. Named by region code, to match the EIA files."""
    return RAW_DIR / f"{region}_{start_date}_{end_date}.json"


def save_raw(payload: dict, path: Path) -> None:
    """Save the response exactly as returned."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload))


if __name__ == "__main__":
    print(
        f"Extracting weather for {len(REGIONS)} regions, {START_DATE} to {END_DATE}\n"
    )
    for region, info in REGIONS.items():
        path = raw_path(region, START_DATE, END_DATE)
        if path.exists():
            print(f"{region}: already extracted, skipping ({path})")
            continue
        payload = fetch_weather(info["lat"], info["lon"], START_DATE, END_DATE)
        save_raw(payload, path)
        hours = len(payload["hourly"]["time"])
        print(f"{region} ({info['city']}): saved {hours:,} hours to {path}")
        time.sleep(0.5)  # be polite between calls
    print("\nDone.")
