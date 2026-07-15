"""
app/core/settings.py

Settings Manager (Phase 2.5, item 1). One nested JSON config every
module reads from, instead of scattered constants like VOICE_RATE=175
hardcoded inside individual services.

Stored at data/settings.json - human-editable, and diff-friendly in
git. This is deliberately separate from the `settings` table created
in database.py: that table is a flat key/value store, reserved for
future per-user or per-plugin overrides layered on top of this file;
the nested config Vector actually reads day-to-day (voice.rate,
username, theme, ...) lives here because nesting maps naturally onto
JSON and awkwardly onto a flat SQL table.
"""

import json
import os
from copy import deepcopy

SETTINGS_PATH = os.path.join("data", "settings.json")

DEFAULT_SETTINGS = {
    "theme": "holographic",
    "username": "Boss",
    "voice": {
        "engine": "pyttsx3",
        "rate": 175,
        "volume": 1.0,
    },
    "camera": {
        "default": 0,
    },
    "developer_mode": True,
}


class SettingsManager:
    def __init__(self, path: str = SETTINGS_PATH):
        self.path = path
        self._data = deepcopy(DEFAULT_SETTINGS)
        self.load()

    def load(self) -> None:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as handle:
                    loaded = json.load(handle)
                self._deep_merge(self._data, loaded)
            except (OSError, json.JSONDecodeError):
                pass  # fall back to defaults rather than crash on a bad file
        else:
            self.save()  # write defaults out on first run

    def save(self) -> None:
        directory = os.path.dirname(self.path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(self._data, handle, indent=2)

    def get(self, dotted_key: str, default=None):
        node = self._data
        for part in dotted_key.split("."):
            if isinstance(node, dict) and part in node:
                node = node[part]
            else:
                return default
        return node

    def set(self, dotted_key: str, value, save: bool = True) -> None:
        parts = dotted_key.split(".")
        node = self._data
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = value
        if save:
            self.save()

    @staticmethod
    def _deep_merge(base: dict, incoming: dict) -> None:
        for key, value in incoming.items():
            if isinstance(value, dict) and isinstance(base.get(key), dict):
                SettingsManager._deep_merge(base[key], value)
            else:
                base[key] = value


# Single shared instance, same pattern as event_bus - any module can do
#   from app.core.settings import settings
settings = SettingsManager()
