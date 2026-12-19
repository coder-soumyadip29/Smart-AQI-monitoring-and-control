"""Pollution scenarios. Values are 'added pollution per tick' (1 tick = 1 update, ~2 s).
Each scenario runs for `duration` ticks, then the source stops and air slowly clears.

FAN_RECOVERY is not a button: it happens automatically whenever
control/fan_status == true (see VirtualNode.step)."""

SCENARIOS = {
    "NORMAL":        {"label": "Normal Air",          "pm25": 0.0,  "pm10": 0.0,  "gas": 0.0,   "duration": 0},
    "SMOKE_SPIKE":   {"label": "Smoke / Incense",     "pm25": 18.0, "pm10": 28.0, "gas": 10.0,  "duration": 30},
    "GAS_LEAK":      {"label": "Sudden Gas Leak",     "pm25": 0.5,  "pm10": 0.8,  "gas": 110.0, "duration": 30},
    "TRAFFIC_SURGE": {"label": "Heavy Traffic Surge", "pm25": 6.0,  "pm10": 10.0, "gas": 18.0,  "duration": 40},
}

NATURAL_DECAY = 0.03   # air clears 3% of the extra pollution per tick by itself
FAN_DECAY = 0.15       # exhaust fan at full speed clears 15% per tick
