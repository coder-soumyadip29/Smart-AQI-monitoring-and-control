"""Drop-in Supabase replacement for FirebaseClient.
Implements the same 4 methods: get, set, update, recent_sensor_data."""
import config


def _is_leaf_object(path: str) -> bool:
    """Paths whose dict values should be stored as a single JSON object row."""
    parts = path.split("/")
    if parts[0] in ("sensor_data", "alerts") and len(parts) == 2:
        return True
    if parts[0] == "predictions" and len(parts) == 3:
        return True
    if parts[0] == "nodes" and len(parts) == 3 and parts[2] in ("location", "latest"):
        return True
    if path in ("system/gateway", "simulator/status", "simulator/command"):
        return True
    return False


def _flatten(path: str, value) -> list[tuple[str, object]]:
    """Expand container dicts (e.g. `control`) into individual leaf path rows."""
    p = path.strip("/")
    if isinstance(value, dict) and value and not _is_leaf_object(p):
        items = []
        for k, v in value.items():
            sub = f"{p}/{k}" if p else str(k)
            items.extend(_flatten(sub, v))
        return items
    return [(p, value)]


class SupabaseClient:
    def __init__(self):
        if not config.SUPABASE_URL or not config.SUPABASE_KEY:
            raise SystemExit("SUPABASE_URL / SUPABASE_KEY is empty. Fill backend/.env first.")
        from supabase import create_client
        self.sb = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
        self.table = "kv_store"

    def _norm(self, path: str) -> str:
        return path.strip("/")

    def get(self, path: str):
        p = self._norm(path)
        res = self.sb.table(self.table).select("value").eq("path", p).execute()
        if res.data:
            return res.data[0]["value"]
        rows = (
            self.sb.table(self.table)
            .select("path,value")
            .like("path", f"{p}/%")
            .execute()
            .data
        )
        if not rows:
            return None
        out = {}
        for row in rows:
            rel = row["path"][len(p) + 1 :].split("/")
            cur = out
            for part in rel[:-1]:
                cur = cur.setdefault(part, {})
            cur[rel[-1]] = row["value"]
        return out

    def set(self, path: str, value):
        p = self._norm(path)
        if value is None:
            self.sb.table(self.table).delete().eq("path", p).execute()
            self.sb.table(self.table).delete().like("path", f"{p}/%").execute()
            return
        to_upsert = [{"path": k, "value": v} for k, v in _flatten(p, value) if v is not None]
        if to_upsert:
            self.sb.table(self.table).upsert(to_upsert).execute()

    def update(self, updates: dict):
        to_upsert = []
        to_delete = []
        for path, value in updates.items():
            p = self._norm(path)
            if value is None:
                to_delete.append(p)
            else:
                for k, v in _flatten(p, value):
                    if v is None:
                        to_delete.append(k)
                    else:
                        to_upsert.append({"path": k, "value": v})
        if to_upsert:
            self.sb.table(self.table).upsert(to_upsert).execute()
        if to_delete:
            self.sb.table(self.table).delete().in_("path", to_delete).execute()

    def recent_sensor_data(self, limit=100):
        """Newest `limit` sensor_data records, oldest first (keys are time-sortable)."""
        rows = (
            self.sb.table(self.table)
            .select("path,value")
            .like("path", "sensor_data/%")
            .order("path", desc=True)
            .limit(limit)
            .execute()
            .data
        )
        return [r["value"] for r in reversed(rows)]
