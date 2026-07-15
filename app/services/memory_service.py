"""
app/services/memory_service.py

Persistent memory (Phase 2.5, item 2). Subscribes to the same
VOICE_TEXT_RECEIVED / AI_RESPONSE_READY events the Chat page listens
to, and writes every exchange into the `conversations` table - so
conversation history survives closing the app. Seed for real
long-term memory (semantic search, user preferences) later.
"""

from datetime import datetime, timezone

from app.core.event_bus import event_bus
from app.core.events import VOICE_TEXT_RECEIVED, AI_RESPONSE_READY


class MemoryService:
    def __init__(self, database):
        self.database = database
        event_bus.subscribe(VOICE_TEXT_RECEIVED, lambda text: self._log("user", text))
        event_bus.subscribe(AI_RESPONSE_READY, lambda text: self._log("vector", text))

    def _log(self, sender: str, message: str) -> None:
        self.database.execute(
            "INSERT INTO conversations (sender, message, created_at) VALUES (?, ?, ?)",
            (sender, message, datetime.now(timezone.utc).isoformat()),
        )

    def recent(self, limit: int = 50) -> list:
        rows = self.database.fetchall(
            "SELECT sender, message, created_at FROM conversations ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        return list(reversed(rows))
