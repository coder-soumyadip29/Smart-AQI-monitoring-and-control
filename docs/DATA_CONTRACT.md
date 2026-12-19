# Firebase Data Contract (single source of truth)

Simulator, AI engine, dashboard and the future ESP32 ALL use these exact paths.

```json
{
  "nodes": {
    "node_01": {
      "location": { "name": "Sector A - Lab Room", "lat": 22.62, "lng": 88.39 },
      "latest": { "aqi": 82, "pm25": 24, "pm10": 48, "gas_raw": 195, "rssi": -68,
                  "battery": 94, "timestamp": 1797604000 },
      "source": "SIMULATOR"
    }
  },
  "sensor_data": { "<key>": { "node_id": "node_01", "aqi": 82, "pm25": 24, "timestamp": 1797604000 } },
  "control": { "mode": "AUTO", "fan_status": false, "fan_speed": 0,
               "trigger_reason": "BASELINE_SAFE", "predicted_aqi_5s": 85 },
  "alerts": { "<key>": { "node_id": "node_01", "slope": 10.4, "action": "FAN_ON_PREEMPTIVE",
                         "seconds_saved": 16, "timestamp": 1797604010 } }
}
```

## Small additions (safe extras)
| Path | Who writes | Purpose |
|---|---|---|
| `system/mode` | simulator / gateway | `DIGITAL_TWIN` or `LIVE_HARDWARE` - drives the UI badge |
| `system/gateway` | simulator | gateway pin for the map |
| `system/heartbeat` | simulator / gateway | unix seconds, lets UI show "online" |
| `simulator/command` | dashboard | `{ "scenario": "SMOKE_SPIKE", "node_id": "node_01", "issued_at": 1797604000 }` - change `issued_at` each click |
| `simulator/status` | simulator | which scenarios are running |
| `control/slope`, `control/smoothed_aqi`, `control/last_ai_run` | AI engine | extra forecast info for the dashboard |
| `predictions/node_01/<key>` | AI engine | `{timestamp, horizon_ts, predicted, aqi}` - dashed chart line (last 60 kept) |
| `stats/seconds_saved_total`, `stats/preemptive_triggers` | AI engine | KPI cards |
| `hardware_test/*` | Wokwi ESP32 | Step 5 test writes only |
| `nodes/*/latest/packet_delay_ms` | simulator | simulated LoRa delay (optional) |

Scenarios: `NORMAL`, `SMOKE_SPIKE`, `GAS_LEAK`, `TRAFFIC_SURGE`. `node_id` can be `ALL`.
Fan Recovery is automatic: AQI drops whenever `control/fan_status == true`.

`sensor_data` keys are time-sortable strings (`<ms>_<node>`); the real ESP32 can use normal Firebase push IDs - both sort oldest to newest.
