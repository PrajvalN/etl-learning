import pandas as pd
import requests

from config import REGIONS

URL = "https://archive-api.open-meteo.com/v1/archive"
region = REGIONS["ISNE"]  # Boston, from config.py

# 1. What we're asking for (names exactly as in the docs)
params = {
    "latitude": region["lat"],
    "longitude": region["lon"],
    "start_date": "2026-08-01",
    "end_date": "2026-08-02",
    "hourly": "temperature_2m,relative_humidity_2m",  # several variables: comma-separated
    "timezone": "GMT",  # match EIA's UTC
}

# 2. Call the API (no key needed)
response = requests.get(URL, params=params, timeout=30)
print("HTTP status:", response.status_code)
response.raise_for_status()
payload = response.json()

# 3. Look at the extras around the data
print("Top-level keys:", list(payload.keys()))
print(
    f"Requested ({region['lat']}, {region['lon']}) -> grid cell ({payload['latitude']}, {payload['longitude']})"
)
print("Units:", payload["hourly_units"])

# 4. Column layout -> table (pandas pairs the lists by position)
df = pd.DataFrame(payload["hourly"])
print("\nShape (rows, columns):", df.shape)
print(df.head(8).to_string())
print(
    "\nTemperature range:",
    df["temperature_2m"].min(),
    "to",
    df["temperature_2m"].max(),
    "°C",
)
