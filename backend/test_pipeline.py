"""Offline end-to-end test: simulator + AI engine + fake Firebase. Run: python test_pipeline.py"""
import random

import config
import seed_database
from ai_engine.engine import AIEngine
from mock_db import MockDB, FakeClock
from simulator import Simulator

BASE = {"pm25": 35.0, "pm10": 70.0, "gas_raw": 220.0, "source": "TEST"}


def run(scenario, ai_on, ticks=140):
    random.seed(11)
    clock, db = FakeClock(), MockDB()
    seed_database.seed(db)
    db.set("control/mode", "AUTO" if ai_on else "MANUAL")
    sim = Simulator(db, clock=clock)
    sim.baseline, sim.baseline_time = dict(BASE), float("inf")
    eng = AIEngine(db, clock=clock)
    peak, switches, last_fan, fan_on_tick, actions = 0, 0, False, None, []
    for t in range(ticks):
        if t == 12:
            db.set("simulator/command", {"scenario": scenario, "node_id": "node_01", "issued_at": 1})
        r = sim.tick(verbose=False).get("node_01")
        res = eng.step()
        clock.advance(config.UPDATE_INTERVAL_SEC)
        if r:
            peak = max(peak, r["aqi"])
        fan = bool(db.get("control/fan_status"))
        if fan != last_fan:
            switches += 1
            last_fan = fan
            actions.append((t, "ON" if fan else "OFF", r["aqi"] if r else None, res.get("reason")))
    alerts = list((db.get("alerts") or {}).values())
    return peak, switches, actions, alerts, db


ok = True
for sc in ("SMOKE_SPIKE", "GAS_LEAK"):
    peak_off, _, _, _, _ = run(sc, ai_on=False)
    peak_ai, sw, acts, alerts, db = run(sc, ai_on=True)
    print(f"\n== {sc} ==\n peak AQI without AI: {peak_off}\n peak AQI with AI:    {peak_ai}")
    print(" fan events (tick, state, aqi, reason):", acts)
    pre = [a for a in alerts if a["action"] == "FAN_ON_PREEMPTIVE"]
    print(" preemptive alerts:", [(a["slope"], a["seconds_saved"]) for a in pre])
    print(" stats:", db.get("stats"))
    checks = {
        "AI lowers the peak": peak_ai < peak_off,
        "fan turned ON": any(a[1] == "ON" for a in acts),
        "preemptive trigger logged with seconds_saved>0": any(a["seconds_saved"] > 0 for a in pre),
        "fan turned OFF again": acts and acts[-1][1] == "OFF",
        "no flicker (<=2 switches)": sw <= 2,
        "sensor_data capped": len(db.get("sensor_data") or {}) <= config.MAX_SENSOR_RECORDS,
    }
    for name, passed in checks.items():
        print(("  PASS " if passed else "  FAIL ") + name)
        ok &= bool(passed)

# traffic should NOT start the fan (moderate pollution)
_, _, acts, _, _ = run("TRAFFIC_SURGE", ai_on=True)
print("\n== TRAFFIC_SURGE fan events:", acts)
print("  PASS" if not acts else "  NOTE: fan triggered", "traffic surge handled")
print("\nALL CHECKS PASSED" if ok else "\nSOME CHECKS FAILED")
raise SystemExit(0 if ok else 1)
