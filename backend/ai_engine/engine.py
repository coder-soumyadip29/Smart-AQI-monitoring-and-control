"""AI Micro-Forecasting Engine (Step 3): forecast + hysteresis fan controller."""
import time
from collections import deque

import config
from ai_engine.forecaster import forecast

# ---- tuning knobs ----
WINDOW = 10            # readings used for the fit
SMOOTH = 3             # moving-average size
HORIZON = 5            # steps ahead
ON_PREDICTED = 250     # fan ON if predicted AQI above this ...
ON_SLOPE = 8.0         # ... AND slope (AQI per step) above this
OFF_FLOOR = 120        # fan OFF only below this ...
OFF_SLOPE = 1.0        # ... AND slope flat or falling
MIN_ON_SECONDS = 10    # anti-flicker: fan stays on at least this long
MAX_PREDICTIONS = 60
MAX_ALERTS = 50


def decide(mode, fan_on, aqi, predicted, slope, held_seconds):
    """Pure hysteresis logic. Returns (action, reason). action: FAN_ON | FAN_OFF | NONE"""
    if mode != "AUTO":
        return "NONE", "MANUAL_OVERRIDE"
    if not fan_on:
        if predicted > ON_PREDICTED and slope > ON_SLOPE:
            return "FAN_ON", "PREDICTIVE_TRIGGER"
        if aqi > config.DANGER_AQI:                      # safety net
            return "FAN_ON", "STATIC_BREACH"
        return "NONE", ("RISING_WATCH" if slope > ON_SLOPE else "BASELINE_SAFE")
    if held_seconds < MIN_ON_SECONDS:
        return "NONE", "FAN_MIN_ON_HOLD"
    if aqi < OFF_FLOOR and slope <= OFF_SLOPE:
        return "FAN_OFF", "RECOVERED_SAFE"
    return "NONE", "FAN_RUNNING"


class AIEngine:
    def __init__(self, client, clock=time.time, node_id=None, step_sec=None):
        self.client, self.clock = client, clock
        self.node_id = node_id or config.FAN_NODE_ID
        self.step_sec = step_sec or config.UPDATE_INTERVAL_SEC
        self.last_switch = 0.0
        self.sec_total = int(client.get("stats/seconds_saved_total") or 0)
        self.triggers = int(client.get("stats/preemptive_triggers") or 0)
        client.set(f"predictions/{self.node_id}", None)          # start the chart fresh
        self.pred_keys = deque()
        self.alert_keys = deque(sorted((client.get("alerts") or {}).keys()))

    def step(self):
        now = self.clock()
        rows = [r for r in self.client.recent_sensor_data(100) if r.get("node_id") == self.node_id][-WINDOW:]
        fc = forecast([r["aqi"] for r in rows], SMOOTH, HORIZON)
        if fc is None:
            return {"status": "WAITING_FOR_DATA", "readings": len(rows)}

        control = self.client.get("control") or {}
        mode = control.get("mode", "AUTO")
        fan_on = bool(control.get("fan_status"))
        aqi, pred, slope = fc["smoothed_aqi"], fc["predicted"], fc["slope"]

        action, reason = decide(mode, fan_on, aqi, pred, slope, now - self.last_switch)
        ts, key = int(now), f"{int(now * 1000)}_{self.node_id}"

        updates = {
            "control/predicted_aqi_5s": round(pred),
            "control/slope": round(slope, 2),
            "control/smoothed_aqi": round(aqi),
            "control/trigger_reason": reason,
            "control/last_ai_run": ts,
            f"predictions/{self.node_id}/{key}": {
                "timestamp": ts, "horizon_ts": ts + int(HORIZON * self.step_sec),
                "predicted": round(pred), "aqi": round(aqi)},
        }
        self.pred_keys.append(key)

        if action == "FAN_ON":
            updates["control/fan_status"] = True
            updates["control/fan_speed"] = 100
            self.last_switch = now
            saved = 0
            if reason == "PREDICTIVE_TRIGGER" and slope > 0:
                # estimate: steps until a plain "AQI > 250" switch would have fired
                saved = max(0, round((config.DANGER_AQI - aqi) / slope * self.step_sec))
                self.sec_total += saved
                self.triggers += 1
                updates["stats/seconds_saved_total"] = self.sec_total
                updates["stats/preemptive_triggers"] = self.triggers
            self._alert(updates, key, "FAN_ON_PREEMPTIVE" if reason == "PREDICTIVE_TRIGGER" else "FAN_ON_THRESHOLD",
                        slope, saved, ts, aqi, pred, reason)
        elif action == "FAN_OFF":
            updates["control/fan_status"] = False
            updates["control/fan_speed"] = 0
            self.last_switch = now
            self._alert(updates, key, "FAN_OFF_RECOVERED", slope, 0, ts, aqi, pred, reason)

        while len(self.pred_keys) > MAX_PREDICTIONS:
            updates[f"predictions/{self.node_id}/{self.pred_keys.popleft()}"] = None
        while len(self.alert_keys) > MAX_ALERTS:
            updates[f"alerts/{self.alert_keys.popleft()}"] = None

        self.client.update(updates)
        return {"aqi": round(aqi), "predicted": round(pred), "slope": round(slope, 1),
                "action": action, "reason": reason}

    def _alert(self, updates, key, action, slope, saved, ts, aqi, pred, reason):
        updates[f"alerts/{key}"] = {"node_id": self.node_id, "slope": round(slope, 1), "action": action,
                                    "seconds_saved": int(saved), "timestamp": ts, "aqi": round(aqi),
                                    "predicted_aqi": round(pred), "reason": reason}
        self.alert_keys.append(key)
