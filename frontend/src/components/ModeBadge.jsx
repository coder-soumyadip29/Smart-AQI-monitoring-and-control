export default function ModeBadge({ mode, online }) {
  const live = mode === "LIVE_HARDWARE";
  return (
    <div className="flex items-center gap-2">
      <span className={`rounded-full px-3 py-1 text-xs font-bold tracking-wide ${live ? "bg-emerald-500/20 text-emerald-300 ring-1 ring-emerald-400" : "bg-amber-500/20 text-amber-300 ring-1 ring-amber-400"}`}>
        {live ? "LIVE HARDWARE" : "DIGITAL TWIN (SIMULATOR)"}
      </span>
      <span className="flex items-center gap-1 text-xs text-slate-400">
        <span className={`h-2 w-2 rounded-full ${online ? "bg-emerald-400" : "bg-red-500"}`} />
        {online ? "data flowing" : "no data"}
      </span>
    </div>
  );
}
