import { useState } from "react";
import { FAN_NODE, setPath } from "../firebase";

const BUTTONS = [
  { id: "SMOKE_SPIKE", label: "Smoke Spike", color: "bg-orange-600" },
  { id: "GAS_LEAK", label: "Gas Leak", color: "bg-red-600" },
  { id: "TRAFFIC_SURGE", label: "Traffic Surge", color: "bg-yellow-600" },
  { id: "NORMAL", label: "Reset to Normal", color: "bg-emerald-600" },
];

export default function DemoControls({ sim }) {
  const [open, setOpen] = useState(false);
  const [target, setTarget] = useState(FAN_NODE);
  const fire = (scenario) => setPath("simulator/command", { scenario, node_id: target, issued_at: Date.now() });
  const active = Object.entries(sim?.active || {});

  return (
    <>
      <button onClick={() => setOpen(true)} className="fixed bottom-4 right-4 z-[1000] rounded-full bg-fuchsia-600 px-5 py-3 text-sm font-bold shadow-lg hover:bg-fuchsia-500">
        Demo Controls
      </button>
      {open && <div className="fixed inset-0 z-[1000] bg-black/50" onClick={() => setOpen(false)} />}
      <aside className={`fixed right-0 top-0 z-[1001] h-full w-80 max-w-full transform bg-slate-900 p-5 shadow-2xl transition-transform ${open ? "translate-x-0" : "translate-x-full"}`}>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-bold">Demo Controls</h2>
          <button onClick={() => setOpen(false)} className="text-slate-400 hover:text-white">Close</button>
        </div>
        <label className="text-xs text-slate-400">Inject into</label>
        <select value={target} onChange={(e) => setTarget(e.target.value)} className="mb-4 mt-1 w-full rounded-lg bg-slate-800 p-2 text-sm">
          <option value="node_01">node_01 - Lab Room (has the fan)</option>
          <option value="node_02">node_02 - Market Road</option>
          <option value="node_03">node_03 - Park</option>
          <option value="node_04">node_04 - Salt Lake</option>
          <option value="node_05">node_05 - Bus Terminus</option>
          <option value="ALL">ALL nodes</option>
        </select>
        <div className="space-y-2">
          {BUTTONS.map((b) => (
            <button key={b.id} onClick={() => fire(b.id)} className={`w-full rounded-lg py-3 text-sm font-semibold ${b.color} hover:brightness-110`}>{b.label}</button>
          ))}
        </div>
        <div className="mt-5 text-xs text-slate-400">
          Running now: {active.length ? active.map(([n, s]) => `${n}: ${s}`).join(", ") : "nothing (normal air)"}
        </div>
        <p className="mt-3 text-xs text-slate-500">Fan Recovery is automatic: once the fan is ON, the Lab Room AQI falls on its own.</p>
      </aside>
    </>
  );
}
