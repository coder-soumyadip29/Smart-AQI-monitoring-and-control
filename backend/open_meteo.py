"""Fetch REAL current air quality for a city from Open-Meteo (free, no API key)."""
import requests

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

# Used if the internet / API is down, so the demo never breaks on stage.
FALLBACK = {"pm25": 35.0, "pm10": 70.0, "gas_raw": 220.0, "source": "FALLBACK"}


def fetch_baseline(lat, lng):
    try:
        r = requests.get(URL, params={
            "latitude": lat, "longitude": lng,
            "current": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,us_aqi",
        }, timeout=8)
        r.raise_for_status()
        cur = r.json()["current"]
        pm25 = float(cur.get("pm2_5") or FALLBACK["pm25"])
        pm10 = float(cur.get("pm10") or FALLBACK["pm10"])
        co = float(cur.get("carbon_monoxide") or 0)      # ug/m3
        no2 = float(cur.get("nitrogen_dioxide") or 0)    # ug/m3
        # Heuristic: turn CO/NO2 into a fake MQ-135 ADC reading (0-4095)
        gas_raw = 150 + min(co / 15, 250) + min(no2 * 1.5, 150)
        return {"pm25": pm25, "pm10": pm10, "gas_raw": gas_raw, "source": "OPEN_METEO"}
    except Exception as e:  # noqa
        print(f"[open-meteo] failed ({e}); using fallback baseline")
        return dict(FALLBACK)
