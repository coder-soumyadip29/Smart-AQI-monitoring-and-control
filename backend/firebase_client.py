"""Thin wrapper around firebase-admin so the rest of the code stays simple.
MockDB (mock_db.py) has the same methods, so everything can be tested offline."""
from pathlib import Path

import config


class FirebaseClient:
    def __init__(self):
        if not config.FIREBASE_DB_URL:
            raise SystemExit("FIREBASE_DB_URL is empty. Copy backend/.env.example to backend/.env and fill it in.")
        if not Path(config.FIREBASE_CREDENTIALS).exists():
            raise SystemExit(f"Service account key not found at: {config.FIREBASE_CREDENTIALS}\n"
                             "See docs/01_FIREBASE_SETUP.md (Part C).")
        import firebase_admin
        from firebase_admin import credentials, db
        self._db = db
        if not firebase_admin._apps:
            cred = credentials.Certificate(config.FIREBASE_CREDENTIALS)
            firebase_admin.initialize_app(cred, {"databaseURL": config.FIREBASE_DB_URL})
        self.root = db.reference("/")

    def get(self, path):
        return self._db.reference(path).get()

    def set(self, path, value):
        """set(path, None) deletes the path (the SDK itself refuses None)."""
        if value is None:
            self._db.reference(path).delete()
        else:
            self._db.reference(path).set(value)

    def update(self, updates: dict):
        """Multi-path update in ONE network call. A value of None deletes that path."""
        self.root.update(updates)

    def recent_sensor_data(self, limit=100):
        """Newest `limit` sensor_data records, oldest first (keys are time-sortable)."""
        data = self._db.reference("sensor_data").order_by_key().limit_to_last(limit).get()
        if not data:
            return []
        return [data[k] for k in sorted(data)]
