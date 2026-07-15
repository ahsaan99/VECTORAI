"""
app/services/logger_service.py

Logging Service (Phase 2.5, item 3). The Developer Console is great
for live debugging but its history disappears when the app closes -
this writes the same event stream to logs/YYYY-MM-DD.log so a bug
that happened five minutes ago (or yesterday) is still inspectable.

Subscribes to every event via event_bus.subscribe_all(), same as
DevConsole - the two are independent, so removing one doesn't affect
the other.
"""

import os
import time
from datetime import date

from app.core.event_bus import event_bus

LOG_DIR = "logs"


class LoggerService:
    def __init__(self, log_dir: str = LOG_DIR):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        event_bus.subscribe_all(self._on_event)

    def _current_log_path(self) -> str:
        return os.path.join(self.log_dir, f"{date.today().isoformat()}.log")

    def _on_event(self, event_name: str, args: tuple, kwargs: dict) -> None:
        ts = time.strftime("%H:%M:%S")
        parts = [repr(a) for a in args] + [f"{k}={v!r}" for k, v in kwargs.items()]
        payload = ", ".join(parts)
        line = f"{ts}  {event_name}"
        if payload:
            line += f"  {payload}"
        try:
            with open(self._current_log_path(), "a", encoding="utf-8") as handle:
                handle.write(line + "\n")
        except OSError:
            pass  # logging must never crash the app
