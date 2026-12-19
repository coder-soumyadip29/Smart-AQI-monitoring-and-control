"""In-memory fake of Firebase (same methods as FirebaseClient) for offline tests / --dry-run."""
import copy


class FakeClock:
    """A clock you advance by hand, so tests run instantly."""
    def __init__(self, start=1_800_000_000.0):
        self.t = float(start)

    def __call__(self):
        return self.t

    def advance(self, sec):
        self.t += sec


def _parts(path):
    return [p for p in path.strip("/").split("/") if p]


class MockDB:
    def __init__(self):
        self.data = {}

    def get(self, path):
        node = self.data
        for p in _parts(path):
            if not isinstance(node, dict) or p not in node:
                return None
            node = node[p]
        return copy.deepcopy(node)

    def set(self, path, value):
        parts = _parts(path)
        if not parts:
            self.data = copy.deepcopy(value) if value else {}
            return
        node = self.data
        for p in parts[:-1]:
            if not isinstance(node.get(p), dict):
                node[p] = {}
            node = node[p]
        if value is None:
            node.pop(parts[-1], None)
        else:
            node[parts[-1]] = copy.deepcopy(value)

    def update(self, updates):
        for path, value in updates.items():
            self.set(path, value)

    def recent_sensor_data(self, limit=100):
        d = self.get("sensor_data") or {}
        return [d[k] for k in sorted(d)[-limit:]]
