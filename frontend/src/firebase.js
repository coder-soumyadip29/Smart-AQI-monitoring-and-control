import { createClient } from "@supabase/supabase-js";

const url = import.meta.env.VITE_SUPABASE_URL;
const key = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY;

export const configured = Boolean(url && key);
export const supabase = configured ? createClient(url, key) : null;
export const db = supabase;
export const KV_TABLE = "kv_store";

export const DANGER_AQI = 250;
export const FAN_NODE = "node_01";

const norm = (path) => path.replace(/^\/+|\/+$/g, "");

export async function setPath(path, value) {
  if (!supabase) return;
  const p = norm(path);
  if (value === null || value === undefined) {
    await supabase.from(KV_TABLE).delete().eq("path", p);
    await supabase.from(KV_TABLE).delete().like("path", `${p}/%`);
    return;
  }
  await supabase.from(KV_TABLE).upsert({ path: p, value });
}

export async function updatePath(parentPath, patch) {
  if (!supabase) return;
  const base = norm(parentPath);
  const rows = [];
  const deletes = [];
  for (const [k, v] of Object.entries(patch)) {
    const p = base ? `${base}/${k}` : norm(k);
    if (v === null || v === undefined) deletes.push(p);
    else rows.push({ path: p, value: v });
  }
  if (rows.length) await supabase.from(KV_TABLE).upsert(rows);
  if (deletes.length) await supabase.from(KV_TABLE).delete().in("path", deletes);
}
