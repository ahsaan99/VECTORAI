"""
app/core/app_manager.py

The single object that owns plugin lifecycle plus the foundation
services every plugin can assume exist: a database, disk logging, and
conversation memory. AppManager is the composition root, so it's the
one place allowed to import concrete services directly rather than
only talking through the event bus - everything downstream of it
still only knows about the bus.
"""

from datetime import datetime, timezone

from app.core.event_bus import event_bus
from app.core.module_loader import discover_plugins
from app.core.plugin_base import Plugin
from app.core.database import Database
from app.services.logger_service import LoggerService
from app.services.memory_service import MemoryService


class AppManager:
    def __init__(self):
        self.event_bus = event_bus
        self.plugins: dict[str, Plugin] = {}

        # Foundation services, ready before any feature plugin loads.
        self.database = Database()
        self.logger_service = LoggerService()
        self.memory_service = MemoryService(self.database)

    def register_plugin(self, plugin: Plugin) -> None:
        plugin.on_load(self)
        self.plugins[plugin.name] = plugin
        self.database.execute(
            "INSERT INTO plugins (name, version, enabled, loaded_at) VALUES (?, ?, 1, ?) "
            "ON CONFLICT(name) DO UPDATE SET version=excluded.version, "
            "enabled=1, loaded_at=excluded.loaded_at",
            (plugin.name, plugin.version, datetime.now(timezone.utc).isoformat()),
        )

    def load_plugins(self, package_name: str = "app.plugins") -> list[str]:
        """Discover and register every plugin in `package_name`.
        Returns the list of plugin names that were loaded."""
        loaded = []
        for plugin in discover_plugins(package_name):
            self.register_plugin(plugin)
            loaded.append(plugin.name)
        return loaded

    def get_plugin(self, name: str) -> Plugin | None:
        return self.plugins.get(name)

    def shutdown(self) -> None:
        for plugin in self.plugins.values():
            plugin.on_unload()
