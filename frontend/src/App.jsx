import { configured, FAN_NODE } from "./firebase";
import { useNow, useTail, useValue } from "./hooks/useRtdb";
import ModeBadge from "./components/ModeBadge";
import KpiCards from "./components/KpiCards";
import AqiChart from "./components/AqiChart";
import FanCard from "./components/FanCard";
import CityMap from "./components/CityMap";
import AlertTimeline from "./components/AlertTimeline";
import DemoControls from "./components/DemoControls";

export default function App() {
  const now = useNow();
  const nodes = useValue("nodes");
  const control = useValue("control");
  const system = useValue("system");
  const stats = useValue("stats");
  const sim = useValue("simulator/status");
  const allData = useTail("sensor_data", 200);
  const predRows = useTail(`predictions/${FAN_NODE}`, 60);
  const alerts = useTail("alerts", 30);

  const history = allData.filter((r) => r.node_id === FAN_NODE);
  const online = system?.heartbeat ? now / 1000 - system.heartbeat < 15 : false;

  if (!configured) {
    return (
      <div className="mx-auto max-w-xl p-8 text-slate-200">
        <h1 className="text-2xl font-bold text-amber-300">Supabase not configured</h1>
        <p className="mt-3">Set <code>VITE_SUPABASE_URL</code> and <code>VITE_SUPABASE_PUBLISHABLE_KEY</code> in <code>frontend/.env</code>, then restart <code>npm run dev</code>.</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 p-4 text-slate-100">
      <header className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-bold">AQI Command Center</h1>
          <p className="text-xs text-slate-400">Proactive control via LoRaWAN + Edge-Cloud micro-forecasting</p>
        </div>
        <ModeBadge mode={system?.mode} online={online} />
      </header>

      <div className="space-y-4">
        <KpiCards latest={nodes?.[FAN_NODE]?.latest} control={control} stats={stats} />
        <div className="grid gap-4 lg:grid-cols-3">
          <div className="space-y-4 lg:col-span-2">
            <AqiChart history={history} predictions={predRows} />
            <CityMap nodes={nodes} gateway={system?.gateway} />
          </div>
          <div className="space-y-4">
            <FanCard control={control} />
            <AlertTimeline alerts={alerts} />
          </div>
        </div>
      </div>
      <DemoControls sim={sim} />
    </div>
  );
}
