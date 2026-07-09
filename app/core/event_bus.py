"""
app/core/event_bus.py

A minimal publish/subscribe event bus. Widgets and services subscribe
to what they care about and stay decoupled from whoever raises the
event - a VoiceService can call

    event_bus.publish(Events.VOICE_TEXT_RECEIVED, "open chrome")

without knowing that the orb, the chat log, and the assistant pipeline
are all listening.

Also supports a wildcard "subscribe_all", used by the Developer
Console to log every event that crosses the bus without each publisher
needing to know the console exists.

Deliberately dependency-free (no Qt import) so non-UI modules
(planner, memory, automation, etc.) can use it too. All publishes in
this codebase happen on the main/GUI thread by design - background
threads (mic capture, TTS) hand results back via a queue polled by a
QTimer rather than publishing directly - so subscribers are free to
touch Qt widgets safely.
"""

from collections import defaultdict
from typing import Callable


class EventBus:
    def __init__(self):
        self._subscribers: dict[str, list[Callable]] = defaultdict(list)
        self._global_listeners: list[Callable] = []

    def subscribe(self, event_name: str, callback: Callable) -> None:
        self._subscribers[event_name].append(callback)

    def unsubscribe(self, event_name: str, callback: Callable) -> None:
        if callback in self._subscribers.get(event_name, []):
            self._subscribers[event_name].remove(callback)

    def subscribe_all(self, callback: Callable) -> None:
        """callback(event_name, args_tuple, kwargs_dict) - fires for every event."""
        self._global_listeners.append(callback)

    def publish(self, event_name: str, *args, **kwargs) -> None:
        for listener in list(self._global_listeners):
            listener(event_name, args, kwargs)
        for callback in list(self._subscribers.get(event_name, [])):
            callback(*args, **kwargs)


# Single shared instance for the whole app. Modules just do:
#   from app.core.event_bus import event_bus
event_bus = EventBus()
