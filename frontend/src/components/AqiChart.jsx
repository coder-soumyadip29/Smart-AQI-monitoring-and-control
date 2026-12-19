import { CartesianGrid, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { DANGER_AQI } from "../firebase";
import { fmtTime } from "../utils";

export default function AqiChart({ history, predictions }) {
  // merge actual readings and predictions onto one time axis
  const map = new Map();
  history.slice(-40).forEach((r) => map.set(r.timestamp, { t: r.timestamp, actual: r.aqi }));
  predictions.slice(-40).forEach((p) => {
    const row = map.get(p.horizon_ts) || { t: p.horizon_ts };
    row.predicted = p.predicted;
    map.set(p.horizon_ts, row);
  });
  const data = [...map.values()].sort((a, b) => a.t - b.t);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
      <h2 className="mb-2 text-sm font-semibold text-slate-200">Actual vs AI-Predicted AQI (Lab Room)</h2>
      <div className="h-72">
        <ResponsiveContainer>
          <LineChart data={data} margin={{ top: 8, right: 16, left: -8, bottom: 0 }}>
            <CartesianGrid stroke="#1e293b" />
            <XAxis dataKey="t" type="number" domain={["dataMin", "dataMax"]} tickFormatter={fmtTime} stroke="#64748b" tick={{ fontSize: 11 }} minTickGap={40} />
            <YAxis stroke="#64748b" domain={[0, (max) => Math.max(300, Math.ceil(max / 50) * 50)]} tick={{ fontSize: 11 }} />
            <Tooltip labelFormatter={fmtTime} contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
            <Legend />
            <ReferenceLine y={DANGER_AQI} stroke="#ef4444" strokeWidth={2} label={{ value: "DANGER 250", fill: "#ef4444", fontSize: 11, position: "insideTopLeft" }} />
            <Line name="Actual AQI" dataKey="actual" stroke="#38bdf8" strokeWidth={2.5} dot={false} connectNulls isAnimationActive={false} />
            <Line name="AI Predicted (+5)" dataKey="predicted" stroke="#f59e0b" strokeWidth={2} strokeDasharray="6 4" dot={false} connectNulls isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
