"""One virtual LoRa sensor node (MQ-135 + PMS5003 + ESP32 + SX1278), in software."""
import math
import random
import time

import aqi_utils
import config
from scenarios import SCENARIOS, NATURAL_DECAY, FAN_DECAY


def _distance_m(lat1, lng1, lat2, lng2):
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


class VirtualNode:
    def __init__(self, cfg):
        self.id = cfg["id"]
        self.name = cfg["name"]
        self.lat, self.lng = cfg["lat"], cfg["lng"]
        self.pm_factor = cfg["pm_factor"]
        self.has_fan = (self.id == config.FAN_NODE_ID)

        # extra pollution on top of the city baseline
        self.ex_pm25 = self.ex_pm10 = self.ex_gas = 0.0
        self.scenario = "NORMAL"
        self.ticks_left = 0

        self.battery = random.uniform(88.0, 100.0)
        d = _distance_m(self.lat, self.lng, config.GATEWAY["lat"], config.GATEWAY["lng"])
        # simple path-loss model: farther node = weaker signal
        self.rssi_base = -50 - 22 * math.log10(max(d, 10) / 10)

    # ------------------------------------------------------------------
    def start_scenario(self, name):
        if name not in SCENARIOS:
            return
        if name == "NORMAL":                    # "Reset to Normal" button
            self.scenario, self.ticks_left = "NORMAL", 0
            self.ex_pm25 *= 0.3
            self.ex_pm10 *= 0.3
            self.ex_gas *= 0.3
        else:
            self.scenario = name
            self.ticks_left = SCENARIOS[name]["duration"]

    # ------------------------------------------------------------------
    def step(self, baseline, fan_on=False, fan_speed=100, timestamp=None):
        """Advance 1 tick. Returns a reading dict, or None if the LoRa packet was lost."""
        sc = SCENARIOS[self.scenario]
        fan_on = fan_on and self.has_fan
        speed = (fan_speed or 100) / 100.0

        ramp = 0.5 if (fan_on and self.ticks_left > 0) else 1.0  # fan also dilutes the source
        if self.ticks_left > 0:
            self.ex_pm25 += sc["pm25"] * ramp
            self.ex_pm10 += sc["pm10"] * ramp
            self.ex_gas += sc["gas"] * ramp
            self.ticks_left -= 1
            if self.ticks_left == 0:
                self.scenario = "NORMAL"

        decay = NATURAL_DECAY + (FAN_DECAY * speed if fan_on else 0.0)
        self.ex_pm25 *= (1 - decay)
        self.ex_pm10 *= (1 - decay)
        self.ex_gas *= (1 - decay)

        pm25 = max(1.0, baseline["pm25"] * self.pm_factor + self.ex_pm25 + random.gauss(0, 1.2))
        pm10 = max(2.0, baseline["pm10"] * self.pm_factor + self.ex_pm10 + random.gauss(0, 2.0))
        gas = min(4095, max(0, baseline["gas_raw"] + self.ex_gas + random.gauss(0, 6)))

        self.battery = max(5.0, self.battery - 0.01)

        if random.random() < config.PACKET_LOSS_PROB:
            return None  # simulated LoRa packet loss

        return {
            "aqi": aqi_utils.overall_aqi(pm25, pm10, gas),
            "pm25": round(pm25),
            "pm10": round(pm10),
            "gas_raw": round(gas),
            "rssi": round(self.rssi_base + random.gauss(0, 2)),
            "battery": round(self.battery),
            "packet_delay_ms": random.randint(60, 420),   # simulated LoRa airtime delay
            "timestamp": int(timestamp if timestamp is not None else time.time()),
        }
