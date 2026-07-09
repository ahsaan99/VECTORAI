"""
app/core/module_loader.py

Discovers Plugin subclasses inside a package (default: app.plugins)
without anything having to import them by name. Drop a new file in
app/plugins/ that defines a Plugin subclass, and AppManager.load_plugins()
picks it up automatically on the next launch.
"""

import importlib
import inspect
import pkgutil

from app.core.plugin_base import Plugin


def discover_plugins(package_name: str = "app.plugins") -> list[Plugin]:
    """Import every module in `package_name` and instantiate any Plugin
    subclasses defined directly in it (not merely imported into it)."""
    plugins: list[Plugin] = []

    try:
        package = importlib.import_module(package_name)
    except ModuleNotFoundError:
        return plugins

    if not hasattr(package, "__path__"):
        return plugins

    for _finder, module_name, _is_pkg in pkgutil.iter_modules(
        package.__path__, prefix=package_name + "."
    ):
        module = importlib.import_module(module_name)
        for _attr_name, obj in inspect.getmembers(module, inspect.isclass):
            is_plugin_subclass = issubclass(obj, Plugin) and obj is not Plugin
            defined_here = obj.__module__ == module.__name__
            if is_plugin_subclass and defined_here:
                plugins.append(obj())

    return plugins
