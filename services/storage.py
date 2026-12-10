import json
from datetime import datetime, timezone
from pathlib import Path


class JsonStore:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.settings_path = data_dir / "settings.json"
        self.activity_path = data_dir / "activity.json"
        self.payments_path = data_dir / "payments.json"

    def _read(self, path, default):
        if not path.exists():
            return default
        try:
            return json.loads(path.read_text())
        except (OSError, json.JSONDecodeError):
            return default

    def _write(self, path, value):
        path.write_text(json.dumps(value, indent=2, ensure_ascii=False))

    def settings(self):
        return self._read(self.settings_path, {"app_name": "RHF Termux Manager", "file_size": 0, "file_size_unit": "MB"})

    def save_settings(self, values):
        current = self.settings()
        current.update(values)
        self._write(self.settings_path, current)
        return current

    def activity(self):
        return self._read(self.activity_path, [])[-50:]

    def log(self, event, detail=""):
        items = self._read(self.activity_path, [])
        items.append({"time": datetime.now(timezone.utc).isoformat(), "event": event, "detail": detail})
        self._write(self.activity_path, items[-100:])

    def payments(self):
        return self._read(self.payments_path, {})

    def save_payment(self, signature, payment):
        items = self.payments()
        items[signature] = payment
        self._write(self.payments_path, items)
