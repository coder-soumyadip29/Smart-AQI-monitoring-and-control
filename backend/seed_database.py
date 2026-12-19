"""Writes the starting structure of the database (node locations, default control).
Safe to run many times. Usage:  python seed_database.py"""
import config
from supabase_client import SupabaseClient

DEFAULT_CONTROL = {
    "mode": "AUTO", "fan_status": False, "fan_speed": 0,
    "trigger_reason": "BASELINE_SAFE", "predicted_aqi_5s": 0,
}


def seed(client):
    updates = {"system/mode": "DIGITAL_TWIN",          # DIGITAL_TWIN | LIVE_HARDWARE
               "system/gateway": config.GATEWAY}
    for n in config.NODES:
        updates[f"nodes/{n['id']}/location"] = {"name": n["name"], "lat": n["lat"], "lng": n["lng"]}
        updates[f"nodes/{n['id']}/source"] = "SIMULATOR"
    if client.get("control") is None:                   # don't overwrite a running system
        updates["control"] = DEFAULT_CONTROL
    client.update(updates)
    print("[seed] database structure ready")


if __name__ == "__main__":
    seed(SupabaseClient())
