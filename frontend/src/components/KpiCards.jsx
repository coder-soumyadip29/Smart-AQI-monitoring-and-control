import { aqiColor, aqiLabel } from "../utils";

function Card({ title, value, sub, color }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
      <div className="text-xs uppercase tracking-wider text-slate-400">{title}</div>
      <div className="mt-1 text-3xl font-bold" style={{ color: color || "#f1f5f9" }}>{value}</div>
      <div className="text-xs text-slate-500">{sub}</div>
    </div>
  );
}

export default function KpiCards({ latest, control, stats }) {
  const aqi = latest?.aqi;
  const pred = control?.predicted_aqi_5s;
  const saved = stats?.seconds_saved_total ?? 0;
  return (
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <Card title="Current AQI (Lab Room)" value={aqi ?? "--"} sub={aqiLabel(aqi)} color={aqiColor(aqi)} />
      <Card title="AI Predicted (+5 steps)" value={pred ?? "--"} sub={`slope ${control?.slope ?? "--"} AQI/step`} color={aqiColor(pred)} />
      <Card title="Seconds Saved" value={`${saved}s`} sub="earlier than a static AQI>250 switch" color="#38bdf8" />
      <Card title="Proactive Triggers" value={stats?.preemptive_triggers ?? 0} sub="exposure events prevented" color="#a78bfa" />
    </div>
  );
}
