# 🌬️ Smart AQI Monitoring & Proactive Control — Digital Twin

![Python](https://img.shields.io/badge/Backend-Python%203.10%2B-blue?logo=python&logoColor=white)
![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite%20%2B%20Tailwind-38bdf8?logo=react&logoColor=white)
![Supabase](https://img.shields.io/badge/Database-Supabase%20Realtime-3ecf8e?logo=supabase&logoColor=white)
![AI](https://img.shields.io/badge/AI-Micro--Forecasting%20%2B%20Hysteresis-a78bfa)
![Hardware](https://img.shields.io/badge/IoT-ESP32%20%2F%20LoRaWAN%20Ready-f59e0b)

> **Stop reacting to bad air after it hits.**  
> This Digital Twin simulates a **5-node LoRaWAN air-quality mesh** seeded with **real live data from Open-Meteo**, forecasts AQI spikes **5 steps ahead**, and switches an exhaust fan **ON preemptively**—all synchronized live via **Supabase Realtime**.

---

## 🎯 Why This Project Matters

| Feature | Traditional Reactive System | This Proactive Digital Twin |
|---|---|---|
| **Fan Trigger** | Waits until `AQI > 250` | Predicts `> 250` while rising fast (`slope > 8`) and fires **early** |
| **Relay Flicker** | Chatters near the threshold | **Hysteresis + 10 s minimum ON hold** keeps the fan steady |
| **Measured Benefit** | — | Tracks **Seconds Saved** & **Proactive Triggers** live |
| **Moderate Pollution** | False alarms possible | Ignores slow traffic surges (`slope` too low) |
| **Hardware Testing** | Risky/slow with real smoke | Safe **Digital Twin simulator** with swap-in ESP32 contract |

---

## 🏗️ System Architecture

```mermaid
flowchart LR
  OM["Open-Meteo API<br/>(Real City Baseline)"] --> SIM["Python Simulator<br/>(5 Virtual LoRa Nodes)"]
  SIM --> DB[("Supabase Realtime<br/>public.kv_store")]
  DB <--> AI["AI Engine<br/>(Moving Avg + Linear Regression<br/>+ Hysteresis Controller)"]
  DB <--> UI["React Dashboard<br/>(Leaflet + Recharts)"]
  HW["Future ESP32 / Wokwi<br/>(Same Data Contract)"] -.-> DB
```

---

## 🧠 How the AI Decides (Interactive Flowchart)

```mermaid
flowchart TD
  A["Last 10 AQI readings (node_01)"] --> B["3-point Moving Average"]
  B --> C["Linear Regression Fit"]
  C --> D["Slope (AQI/step) +<br/>Predicted AQI (+5 steps)"]
  D --> E{"mode == AUTO?"}
  E -- No --> M["MANUAL_OVERRIDE<br/>(AI leaves fan alone)"]
  E -- Yes --> F{"Fan currently ON?"}
  F -- No --> G{"predicted > 250<br/>AND slope > 8?"}
  G -- Yes --> ON1["FAN ON<br/>PREDICTIVE_TRIGGER<br/>+ log Seconds Saved"]
  G -- No --> H{"smoothed AQI > 250?"}
  H -- Yes --> ON2["FAN ON<br/>STATIC_BREACH (safety net)"]
  H -- No --> WAIT["BASELINE_SAFE / RISING_WATCH"]
  F -- Yes --> I{"held >= 10s AND<br/>AQI < 120 AND slope <= 1?"}
  I -- Yes --> OFF["FAN OFF<br/>RECOVERED_SAFE"]
  I -- No --> HOLD["FAN_MIN_ON_HOLD / FAN_RUNNING"]
```

**Seconds Saved Formula:**

```text
seconds_saved = ((250 - smoothed_aqi) / slope) * step_time
```

---

## 📊 Verified Offline Benchmark (`backend/test_pipeline.py`)

| Scenario | Peak AQI (No AI) | Peak AQI (With AI) | Seconds Saved | Fan Switches | Result |
|---|---:|---:|---:|---:|---|
| **SMOKE_SPIKE** | `500` | **`183`** | `12s` | `2` (ON → OFF) | ✅ Lowered peak, no flicker |
| **GAS_LEAK** | `292` | **`204`** | `11s` | `2` (ON → OFF) | ✅ Lowered peak, no flicker |
| **TRAFFIC_SURGE** | Moderate | Moderate | `0s` | `0` | ✅ No false trigger |

---

## 🖥️ Dashboard Features & How to Demo

1. **Header Mode Badge** — Shows `DIGITAL TWIN (SIMULATOR)` vs `LIVE HARDWARE` and a live heartbeat indicator (`data flowing`).
2. **4 KPI Cards** — Current AQI (`node_01`), AI Predicted (+5 steps) with slope, total **Seconds Saved**, and **Proactive Triggers**.
3. **Actual vs AI-Predicted Chart** — Live Recharts plot comparing actual AQI (solid blue), AI prediction shifted to its future horizon (dashed amber), and the `DANGER 250` threshold (red line).
4. **Smart City LoRa Mesh Map** — Interactive Leaflet map with 5 nodes (`node_01`–`node_05`) linked to the Central Gateway Hub. Click any node to view AQI, PM2.5, RSSI, battery %, and source.
5. **Virtual Actuator (Exhaust Fan)** — Animated blade speed, relay state (`OPEN`/`CLOSED`), AI trigger reason, plus **`AI AUTO` / `MANUAL`** override controls.
6. **Proactive Alert Timeline** — Logs `PREDICTIVE FAN ON`, `THRESHOLD FAN ON`, and `FAN OFF - RECOVERED` events with timestamps and seconds saved.
7. **Demo Controls Drawer** — Click the floating purple **Demo Controls** button to inject `Smoke Spike`, `Gas Leak`, `Traffic Surge`, or `Reset to Normal` into any node (or `ALL`).

---

<details>
<summary><b>📁 Folder Structure (Click to expand)</b></summary>

```text
Smart-AQI-monitoring-and-control/
├── backend/
│   ├── ai_engine/
│   │   ├── forecaster.py       # Moving average + Linear Regression (+5 step forecast)
│   │   └── engine.py           # Hysteresis fan controller & alert logging
│   ├── secrets/                # Ignored by git (optional legacy Firebase key)
│   ├── .env.example            # Template for SUPABASE_URL & SUPABASE_KEY
│   ├── aqi_utils.py            # PM2.5 / PM10 / gas → AQI conversion
│   ├── config.py               # Nodes, coordinates, intervals, env loading
│   ├── firebase_client.py      # Optional legacy Firebase RTDB client
│   ├── mock_db.py              # In-memory DB + FakeClock for offline tests
│   ├── open_meteo.py           # Live city baseline fetcher
│   ├── requirements.txt        # Python dependencies
│   ├── run_ai_engine.py        # Runs AI engine against Supabase
│   ├── run_all.py              # Starts simulator + AI engine together
│   ├── scenarios.py            # SMOKE_SPIKE, GAS_LEAK, TRAFFIC_SURGE, NORMAL
│   ├── seed_database.py        # Seeds node locations & default control state
│   ├── simulator.py            # 5-node LoRa virtual sensor simulator
│   ├── supabase_client.py      # Drop-in Supabase Realtime kv_store client
│   ├── test_pipeline.py        # End-to-end offline verification test
│   └── virtual_node.py         # Per-node physics, packet loss, battery drain
├── frontend/
│   ├── src/
│   │   ├── components/         # KpiCards, AqiChart, CityMap, FanCard, AlertTimeline, DemoControls, ModeBadge
│   │   ├── hooks/useRtdb.js    # Supabase Realtime hooks (useValue, useTail, useNow)
│   │   ├── firebase.js         # Supabase client adapter & path helpers
│   │   ├── App.jsx             # Main dashboard layout
│   │   └── utils.js            # AQI colors, labels, timestamp formatter
│   ├── .env.example            # Template for VITE_SUPABASE_* variables
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── docs/
│   ├── 01_FIREBASE_SETUP.md    # Legacy Firebase setup reference
│   └── DATA_CONTRACT.md        # Shared JSON path contract for simulator, AI, UI & ESP32
├── firebase/
│   └── database.rules.json     # Legacy Firebase demo rules
└── wokwi/
    ├── diagram.json            # Wokwi ESP32 wiring diagram
    ├── sketch.ino              # ESP32 firmware template
    └── README.md               # Hardware simulation notes
```

</details>

<details>
<summary><b>⚡ Quick Start — Offline Test (No Database Required)</b></summary>

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt

python test_pipeline.py
# Expected: ALL CHECKS PASSED

python simulator.py --dry-run --with-ai --scenario SMOKE_SPIKE --ticks 60 --interval 0.05
```

</details>

<details>
<summary><b>🗄️ Quick Start — Live Mode with Supabase</b></summary>

#### 1. Create the `kv_store` table in Supabase SQL Editor
```sql
create table if not exists public.kv_store (
  path text primary key,
  value jsonb not null,
  updated_at timestamptz not null default now()
);

create index if not exists idx_kv_store_path_prefix
  on public.kv_store (path text_pattern_ops);

grant select, insert, update, delete on table public.kv_store to anon, authenticated;
alter table public.kv_store enable row level security;

-- Open demo policies (lock down with Supabase Auth before production)
create policy "kv_store_demo_select" on public.kv_store for select to anon, authenticated using (true);
create policy "kv_store_demo_insert" on public.kv_store for insert to anon, authenticated with check (true);
create policy "kv_store_demo_update" on public.kv_store for update to anon, authenticated using (true) with check (true);
create policy "kv_store_demo_delete" on public.kv_store for delete to anon, authenticated using (true);

alter publication supabase_realtime add table public.kv_store;
```

#### 2. Configure environment files
- Copy `backend/.env.example` → `backend/.env` and fill in `SUPABASE_URL` and `SUPABASE_KEY`.
- Copy `frontend/.env.example` → `frontend/.env` and fill in `VITE_SUPABASE_URL` and `VITE_SUPABASE_PUBLISHABLE_KEY`.

#### 3. Run the backend (Terminal 1)
```bash
cd backend
python run_all.py
```

#### 4. Run the frontend (Terminal 2)
```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

</details>

<details>
<summary><b>🔌 Hardware Integration (Wokwi / ESP32)</b></summary>

All components follow the same path contract in [`docs/DATA_CONTRACT.md`](docs/DATA_CONTRACT.md).  
See [`wokwi/README.md`](wokwi/README.md) to test the ESP32 sketch and switch `system/mode` to `LIVE_HARDWARE`.

</details>

---

## 🔒 Security Note
- Never commit `backend/.env`, `frontend/.env`, or `backend/secrets/*.json` (already excluded via [`.gitignore`](.gitignore)).
- The included Supabase RLS policies are intentionally open for local/hackathon demos; add Supabase Auth and scoped policies before deploying publicly.

---

## 🚀 Future Enhancements
- Replace linear regression with an LSTM/time-series model incorporating humidity and wind speed.
- Add Telegram/SMS/push notifications on `FAN_ON_PREEMPTIVE`.
- Connect physical ESP32 + PMS5003 + MQ-135 + LoRa SX1278 nodes.
- Add Supabase Auth + per-building RLS isolation for multi-site deployments.
