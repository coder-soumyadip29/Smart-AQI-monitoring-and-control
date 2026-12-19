import { useEffect, useState } from "react";
import { KV_TABLE, supabase } from "../firebase";

const norm = (path) => path.replace(/^\/+|\/+$/g, "");

function buildNested(prefix, rows) {
  if (!rows?.length) return null;
  const out = {};
  for (const row of rows) {
    const rel = row.path.slice(prefix.length + 1).split("/");
    let cur = out;
    for (let i = 0; i < rel.length - 1; i++) {
      if (!cur[rel[i]] || typeof cur[rel[i]] !== "object") cur[rel[i]] = {};
      cur = cur[rel[i]];
    }
    cur[rel[rel.length - 1]] = row.value;
  }
  return out;
}

async function fetchValue(path) {
  const p = norm(path);
  const { data: exact } = await supabase
    .from(KV_TABLE)
    .select("value")
    .eq("path", p)
    .maybeSingle();
  if (exact) return exact.value;
  const { data: rows } = await supabase
    .from(KV_TABLE)
    .select("path,value")
    .like("path", `${p}/%`);
  return buildNested(p, rows);
}

async function fetchTail(path, n) {
  const p = norm(path);
  const { data: rows } = await supabase
    .from(KV_TABLE)
    .select("path,value")
    .like("path", `${p}/%`)
    .order("path", { ascending: false })
    .limit(n);
  if (!rows?.length) return [];
  return rows
    .slice()
    .reverse()
    .map((r) => ({ id: r.path.slice(p.length + 1), ...r.value }));
}

/** Live value at a path. Re-renders whenever it changes in Supabase. */
export function useValue(path) {
  const [value, setValue] = useState(null);
  useEffect(() => {
    if (!supabase) return;
    let active = true;
    const p = norm(path);
    const load = () =>
      fetchValue(p).then((v) => {
        if (active) setValue(v);
      });
    load();
    const channel = supabase
      .channel(`val:${p}`)
      .on(
        "postgres_changes",
        { event: "*", schema: "public", table: KV_TABLE },
        (payload) => {
          const changed = payload.new?.path || payload.old?.path || "";
          if (changed === p || changed.startsWith(`${p}/`)) load();
        }
      )
      .subscribe();
    // Lightweight fallback poll so UI stays fresh even if WS drops
    const timer = setInterval(load, 4000);
    return () => {
      active = false;
      clearInterval(timer);
      supabase.removeChannel(channel);
    };
  }, [path]);
  return value;
}

/** Live list (newest `n` children of a path) as an array sorted oldest -> newest. */
export function useTail(path, n) {
  const [rows, setRows] = useState([]);
  useEffect(() => {
    if (!supabase) return;
    let active = true;
    const p = norm(path);
    const load = () =>
      fetchTail(p, n).then((list) => {
        if (active) setRows(list);
      });
    load();
    const channel = supabase
      .channel(`tail:${p}:${n}`)
      .on(
        "postgres_changes",
        { event: "*", schema: "public", table: KV_TABLE },
        (payload) => {
          const changed = payload.new?.path || payload.old?.path || "";
          if (changed.startsWith(`${p}/`)) load();
        }
      )
      .subscribe();
    const timer = setInterval(load, 4000);
    return () => {
      active = false;
      clearInterval(timer);
      supabase.removeChannel(channel);
    };
  }, [path, n]);
  return rows;
}

/** Re-renders every second so "online / last seen" stays fresh. */
export function useNow() {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, []);
  return now;
}
