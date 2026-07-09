"""
app/core/plugin_base.py

Base class every capability (Voice, Vision, Tasks, Coding, ...)
implements to register itself with the app. A plugin only has to
subclass this, define `name`, and do its wiring - usually just
subscribing its services to the event bus - inside on_load().

Nothing outside module_loader.py and app_manager.py needs to know a
plugin exists in order for it to be discovered and started.
"""


class Plugin:
    name: str = "unnamed_plugin"
    version: str = "0.1.0"

    def on_load(self, app_manager) -> None:
        """Called once, at startup, after discovery. Do your wiring here."""
        pass

    def on_unload(self) -> None:
        """Called on app shutdown (or hot-unload later). Clean up threads/handles here."""
        pass
