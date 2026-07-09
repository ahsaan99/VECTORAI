"""
app/services/assistant_service.py

Step 2.3 - AI Brain, split into the four stages you asked for:

    text -> IntentParser -> Planner -> Executor -> ResponseGenerator -> reply

Each stage is a small, separately testable class so a real NLU model
or LLM call can later replace IntentParser without touching Planner/
Executor/ResponseGenerator, and a real automation backend can replace
Executor without touching the others.

Subscribes itself to VOICE_TEXT_RECEIVED (fired by mic input OR typed
chat - both are the same event, so the brain doesn't care where text
came from) and publishes AI_RESPONSE_READY. No UI code here at all.

Executor only launches applications from a fixed whitelist - the
recognized text is used purely as a *lookup key* into that whitelist,
never interpolated into a shell command, so voice/text input can't
inject arbitrary commands.
"""

import platform
import subprocess
from dataclasses import dataclass, field
from datetime import datetime

from PySide6.QtCore import QTimer, QObject

from app.core.event_bus import event_bus
from app.core.events import VOICE_TEXT_RECEIVED, AI_RESPONSE_READY, ORB_SET_STATE


@dataclass
class Intent:
    name: str
    slots: dict = field(default_factory=dict)


@dataclass
class Action:
    name: str
    slots: dict = field(default_factory=dict)


class IntentParser:
    """text -> Intent. Rule-based for now; swap for a real NLU/LLM call later
    without touching Planner/Executor/ResponseGenerator."""

    def parse(self, text: str) -> Intent:
        t = text.lower().strip()
        if t.startswith("open "):
            return Intent("OPEN_APPLICATION", {"app": t[len("open "):].strip()})
        if any(g in t for g in ("hello", "hi vector", "hey vector", "hi there")):
            return Intent("GREETING")
        if "what time" in t or t == "time" or "the time" in t:
            return Intent("GET_TIME")
        return Intent("UNKNOWN", {"raw": text})


class Planner:
    """Intent -> Action. A pass-through today; the seam where a real
    planner (multi-step plans, clarifying questions, etc.) plugs in later."""

    def plan(self, intent: Intent) -> Action:
        return Action(intent.name, dict(intent.slots))


# Fixed whitelist: voice text can only select a *key* here, never
# supply the command string itself.
APP_LAUNCH_COMMANDS = {
    "chrome": {"Windows": "start chrome", "Darwin": 'open -a "Google Chrome"', "Linux": "google-chrome"},
    "browser": {"Windows": "start chrome", "Darwin": 'open -a "Safari"', "Linux": "xdg-open http://"},
    "notepad": {"Windows": "notepad", "Darwin": "open -a TextEdit", "Linux": "gedit"},
    "calculator": {"Windows": "calc", "Darwin": "open -a Calculator", "Linux": "gnome-calculator"},
}


class Executor:
    """Action -> (success, message). Only OPEN_APPLICATION does anything
    real today, and only for whitelisted app names."""

    def execute(self, action: Action) -> tuple[bool, str | None]:
        if action.name != "OPEN_APPLICATION":
            return True, None

        app = action.slots.get("app", "")
        command_map = APP_LAUNCH_COMMANDS.get(app)
        if command_map is None:
            return False, f"I don't know how to open {app!r} yet."

        command = command_map.get(platform.system())
        if command is None:
            return False, f"Opening {app} isn't supported on this OS yet."

        try:
            subprocess.Popen(command, shell=True)
            return True, f"Opening {app}."
        except Exception as exc:
            return False, f"Couldn't open {app}: {exc}"


class ResponseGenerator:
    """Intent (+ execution result) -> reply text."""

    def generate(self, intent: Intent, success: bool, message: str | None) -> str:
        if intent.name == "GREETING":
            return "Hello! How can I help?"
        if intent.name == "GET_TIME":
            return f"It's {datetime.now().strftime('%I:%M %p')}."
        if intent.name == "UNKNOWN":
            return "I'm not sure how to help with that yet."
        if message:
            return message
        return "Done." if success else "Something went wrong."


class AssistantService(QObject):
    """Wires the four stages above to the event bus."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.intent_parser = IntentParser()
        self.planner = Planner()
        self.executor = Executor()
        self.response_generator = ResponseGenerator()

        event_bus.subscribe(VOICE_TEXT_RECEIVED, self.handle_text)

    def handle_text(self, text: str) -> None:
        event_bus.publish(ORB_SET_STATE, "thinking")
        # Small artificial delay so "Processing..." is visible even for
        # instant rule-based replies - a real LLM call would naturally
        # take this long or more.
        QTimer.singleShot(500, lambda: self._process(text))

    def _process(self, text: str) -> None:
        intent = self.intent_parser.parse(text)
        action = self.planner.plan(intent)
        success, message = self.executor.execute(action)
        reply = self.response_generator.generate(intent, success, message)
        event_bus.publish(AI_RESPONSE_READY, reply)
