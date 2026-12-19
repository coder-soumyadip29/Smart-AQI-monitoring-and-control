"""All settings in one place. Edit NODES to move the virtual sensors around."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass  # fine for --dry-run without python-dotenv

BASE_DIR = Path(__file__).parent

FIREBASE_DB_URL = os.getenv("FIREBASE_DB_URL", "")
FIREBASE_CREDENTIALS = os.getenv(
    "FIREBASE_CREDENTIALS", str(BASE_DIR / "secrets" / "firebase-adminsdk.json")
)
if not Path(FIREBASE_CREDENTIALS).is_absolute():
    FIREBASE_CREDENTIALS = str(BASE_DIR / FIREBASE_CREDENTIALS)

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "") or os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

CITY_LAT = float(os.getenv("CITY_LAT", "22.5726"))   # Kolkata
CITY_LNG = float(os.getenv("CITY_LNG", "88.3639"))

UPDATE_INTERVAL_SEC = float(os.getenv("UPDATE_INTERVAL_SEC", "2"))
MAX_SENSOR_RECORDS = int(os.getenv("MAX_SENSOR_RECORDS", "300"))  # cleanup cap
BASELINE_REFRESH_SEC = 600          # re-fetch Open-Meteo every 10 minutes
PACKET_LOSS_PROB = 0.03             # 3% of LoRa packets "get lost"
DANGER_AQI = 250

# Only this node has the exhaust fan attached (the Lab Room).
FAN_NODE_ID = "node_01"

GATEWAY = {"name": "Central Gateway Hub", "lat": 22.60, "lng": 88.37}

# pm_factor  = how polluted this spot is compared to the city baseline
# Coordinates are around Kolkata/Howrah. Change freely.
NODES = [
    {"id": "node_01", "name": "Sector A - Lab Room",    "lat": 22.62,   "lng": 88.39,   "pm_factor": 1.00},
    {"id": "node_02", "name": "Sector B - Market Road", "lat": 22.5958, "lng": 88.2636, "pm_factor": 1.25},
    {"id": "node_03", "name": "Sector C - Park",        "lat": 22.5545, "lng": 88.3426, "pm_factor": 0.70},
    {"id": "node_04", "name": "Sector D - Salt Lake",   "lat": 22.5867, "lng": 88.4171, "pm_factor": 0.90},
    {"id": "node_05", "name": "Sector E - Bus Terminus","lat": 22.5839, "lng": 88.3426, "pm_factor": 1.35},
]
