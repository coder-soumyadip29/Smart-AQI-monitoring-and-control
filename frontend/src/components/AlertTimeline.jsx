import { fmtTime } from "../utils";

const STYLE = {
  FAN_ON_PREEMPTIVE: ["PREDICTIVE FAN ON", "border-sky-400 text-sky-300"],
  FAN_ON_THRESHOLD: ["THRESHOLD FAN ON", "border-red-400 text-red-300"],
  FAN_OFF_RECOVERED: ["FAN OFF - RECOVERED", "border-emerald-400 text-emerald-300"],
};

export default function AlertTimeline({ alerts }) {
  const rows = [...alerts].reverse();
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
      <h2 className="mb-2 text-sm font-semibold text-slate-200">Proactive Alert Timeline</h2>
      <div className="max-h-72 space-y-2 overflow-y-auto pr-1">
        {rows.length === 0 && <div className="text-sm text-slate-500">No events yet. Use Demo Controls to inject a smoke spike.</div>}
        {rows.map((a) => {
          const [label, cls] = STYLE[a.action] || [a.action, "border-slate-500 text-slate-300"];
          return (
            <div key={a.id} className={`rounded-lg border-l-4 bg-slate-950 p-2 text-sm ${cls}`}>
              <div className="flex justify-between font-semibold"><span>{label}</span><span className="font-mono text-xs text-slate-400">{fmtTime(a.timestamp)}</span></div>
              <div className="text-xs text-slate-400">
                {a.node_id} - AQI {a.aqi ?? "--"} - predicted {a.predicted_aqi ?? "--"} - slope {a.slope}/step
                {a.seconds_saved > 0 && <span className="ml-1 font-bold text-sky-300">- {a.seconds_saved}s saved</span>}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
