"""
app/core/app_manager.py

The single object that owns plugin lifecycle. Vector's main.py/
MainWindow creates one AppManager, calls load_plugins(), and from then
on Voice (and later Vision, Tasks, Coding, ...) are just entries in
app_manager.plugins - nothing else in the UI needs to know they exist,
because every plugin wires itself to the shared event bus.
"""

from app.core.event_bus import event_bus
from app.core.module_loader import discover_plugins
from app.core.plugin_base import Plugin


class AppManager:
    def __init__(self):
        self.event_bus = event_bus
        self.plugins: dict[str, Plugin] = {}

    def register_plugin(self, plugin: Plugin) -> None:
        plugin.on_load(self)
        self.plugins[plugin.name] = plugin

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
