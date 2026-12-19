import { updatePath } from "../firebase";

function Fan({ on, speed }) {
  const dur = on ? `${Math.max(0.25, 1.6 - (speed / 100) * 1.35)}s` : "0s";
  return (
    <svg viewBox="-50 -50 100 100" className="h-28 w-28"
         style={{ animation: on ? `fanspin ${dur} linear infinite` : "none" }}>
      <circle r="46" fill="#0f172a" stroke={on ? "#22c55e" : "#475569"} strokeWidth="3" />
      {[0, 90, 180, 270].map((a) => (
        <path key={a} transform={`rotate(${a})`} d="M0 0 C 8 -12, 22 -34, 4 -40 C -8 -36, -6 -14, 0 0Z" fill={on ? "#38bdf8" : "#64748b"} />
      ))}
      <circle r="6" fill="#e2e8f0" />
    </svg>
  );
}

export default function FanCard({ control }) {
  const mode = control?.mode || "AUTO";
  const on = !!control?.fan_status;
  const speed = control?.fan_speed ?? 0;
  const manual = mode === "MANUAL";
  const write = (patch) => updatePath("control", patch);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
      <h2 className="mb-3 text-sm font-semibold text-slate-200">Virtual Actuator - Exhaust Fan</h2>
      <div className="flex items-center gap-5">
        <Fan on={on} speed={speed || 100} />
        <div className="space-y-1 text-sm">
          <div>Relay: <span className={`rounded px-2 py-0.5 font-mono text-xs font-bold ${on ? "bg-emerald-500/20 text-emerald-300" : "bg-slate-700 text-slate-300"}`}>{on ? "CLOSED (ON)" : "OPEN (OFF)"}</span></div>
          <div className="text-slate-400">Speed: <span className="text-slate-100">{speed}%</span></div>
          <div className="text-slate-400">Reason: <span className="font-mono text-xs text-amber-300">{control?.trigger_reason ?? "--"}</span></div>
        </div>
      </div>

      <div className="mt-4 flex gap-2">
        {["AUTO", "MANUAL"].map((m) => (
          <button key={m} onClick={() => write({ mode: m })}
            className={`flex-1 rounded-lg py-2 text-sm font-semibold ${mode === m ? "bg-sky-500 text-slate-950" : "bg-slate-800 text-slate-300 hover:bg-slate-700"}`}>
            {m === "AUTO" ? "AI AUTO" : "MANUAL"}
          </button>
        ))}
      </div>

      <div className={`mt-3 space-y-2 ${manual ? "" : "pointer-events-none opacity-40"}`}>
        <div className="flex gap-2">
          <button onClick={() => write({ fan_status: true, fan_speed: speed || 100 })} className="flex-1 rounded-lg bg-emerald-600 py-2 text-sm font-semibold">Fan ON</button>
          <button onClick={() => write({ fan_status: false, fan_speed: 0 })} className="flex-1 rounded-lg bg-slate-700 py-2 text-sm font-semibold">Fan OFF</button>
        </div>
        <input type="range" min="10" max="100" step="10" value={speed || 100} className="w-full accent-sky-400"
               onChange={(e) => write({ fan_status: true, fan_speed: Number(e.target.value) })} />
        <div className="text-xs text-slate-500">{manual ? "Manual override active: AI will not touch the fan." : "Switch to MANUAL to use these controls."}</div>
      </div>
    </div>
  );
}
