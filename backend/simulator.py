"""
Virtual Sensor Node & LoRa Simulator  (Step 2)

Real run:             python simulator.py
Offline test:         python simulator.py --dry-run --scenario SMOKE_SPIKE --ticks 40 --interval 0.1
Offline test + AI:    python simulator.py --dry-run --with-ai --scenario SMOKE_SPIKE --ticks 60 --interval 0.05
"""
import argparse
import time
from collections import deque

import config
from open_meteo import fetch_baseline
from scenarios import SCENARIOS
from virtual_node import VirtualNode


class Simulator:
    def __init__(self, client, clock=time.time):
        self.client, self.clock = client, clock
        self.nodes = [VirtualNode(c) for c in config.NODES]
        self.history = deque()          # sensor_data keys, oldest first (for cleanup)
        self.last_cmd_id = None
        self.tick_n = 0
        self.baseline, self.baseline_time = None, 0.0

    def _apply_scenario(self, name, node_id):
        for n in self.nodes:
            if node_id in ("ALL", n.id):
                n.start_scenario(name)
        print(f"[scenario] {name} -> {node_id}")

    def tick(self, verbose=True):
        self.tick_n += 1
        now = self.clock()
        if self.baseline is None or now - self.baseline_time > config.BASELINE_REFRESH_SEC:
            self.baseline = fetch_baseline(config.CITY_LAT, config.CITY_LNG)
            self.baseline_time = now
            print(f"[baseline] {self.baseline}")

        control = self.client.get("control") or {}
        cmd = self.client.get("simulator/command") or {}
        fan_on = bool(control.get("fan_status"))
        fan_speed = control.get("fan_speed") or 0

        if cmd.get("scenario") in SCENARIOS and cmd.get("issued_at") != self.last_cmd_id:
            self.last_cmd_id = cmd.get("issued_at")
            self._apply_scenario(cmd["scenario"], cmd.get("node_id", "node_01"))

        updates, now_ms, readings = {}, int(now * 1000), {}
        for n in self.nodes:
            r = n.step(self.baseline, fan_on=fan_on, fan_speed=fan_speed, timestamp=now)
            if r is None:
                if verbose:
                    print(f"  {n.id}: packet lost")
                continue
            readings[n.id] = r
            updates[f"nodes/{n.id}/latest"] = {k: r[k] for k in
                ("aqi", "pm25", "pm10", "gas_raw", "rssi", "battery", "packet_delay_ms", "timestamp")}
            key = f"{now_ms}_{n.id}"            # time-sortable, like Firebase push IDs
            updates[f"sensor_data/{key}"] = {"node_id": n.id, "aqi": r["aqi"],
                                             "pm25": r["pm25"], "timestamp": r["timestamp"]}
            self.history.append(key)
            if verbose:
                print(f"  {n.id}: AQI {r['aqi']:>3}  PM2.5 {r['pm25']:>3}  gas {r['gas_raw']:>4}  "
                      f"rssi {r['rssi']}  bat {r['battery']}%  {'[FAN ON]' if fan_on and n.has_fan else ''}")

        while len(self.history) > config.MAX_SENSOR_RECORDS:      # cleanup
            updates[f"sensor_data/{self.history.popleft()}"] = None

        updates["system/heartbeat"] = int(now)
        updates["simulator/status"] = {
            "active": {n.id: n.scenario for n in self.nodes if n.ticks_left > 0},
            "tick": self.tick_n,
        }
        self.client.update(updates)
        if verbose:
            print(f"[tick {self.tick_n}] fan={'ON' if fan_on else 'off'}")
        return readings


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true", help="use an in-memory fake Firebase")
    p.add_argument("--with-ai", action="store_true", help="dry-run only: also run the AI engine each tick")
    p.add_argument("--scenario", choices=list(SCENARIOS), help="start a scenario at tick 3")
    p.add_argument("--node", default="node_01", help="node for --scenario (or ALL)")
    p.add_argument("--ticks", type=int, default=0, help="stop after N ticks (0 = run forever)")
    p.add_argument("--force-fan", action="store_true", help="dry-run only: fan is ON (MANUAL mode)")
    p.add_argument("--keep-history", action="store_true", help="don't clear old sensor_data at start")
    p.add_argument("--interval", type=float, default=config.UPDATE_INTERVAL_SEC)
    return p.parse_args()


def main():
    args = parse_args()
    import seed_database
    clock = time.time
    if args.dry_run:
        from mock_db import MockDB, FakeClock
        client, clock = MockDB(), FakeClock(time.time())   # virtual time: +2 s per tick
        if args.force_fan:
            client.set("control", {"mode": "MANUAL", "fan_status": True, "fan_speed": 100})
        seed_database.seed(client)
    else:
        from supabase_client import SupabaseClient
        client = SupabaseClient()
        seed_database.seed(client)
        if not args.keep_history:
            client.set("sensor_data", None)
        print("[simulator] connected to Supabase. Press Ctrl+C to stop.")

    sim = Simulator(client, clock=clock)
    engine = None
    if args.dry_run and args.with_ai:
        from ai_engine.engine import AIEngine
        engine = AIEngine(client, clock=clock)

    try:
        while True:
            t0 = time.time()
            if args.scenario and sim.tick_n == 2:
                client.set("simulator/command", {"scenario": args.scenario, "node_id": args.node, "issued_at": "cli"})
            sim.tick()
            if engine:
                print("  [AI]", engine.step())
            if args.dry_run:
                clock.advance(config.UPDATE_INTERVAL_SEC)
            if args.ticks and sim.tick_n >= args.ticks:
                break
            time.sleep(max(0.0, args.interval - (time.time() - t0)))
    except KeyboardInterrupt:
        print("\n[simulator] stopped")


if __name__ == "__main__":
    main()
