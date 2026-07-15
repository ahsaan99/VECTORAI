"""
app/skills/core_skills.py

Built-in skills every install gets, registered into the shared
skill_registry the same way a future Vision/Gesture/Coding plugin
would register its own - this file is the reference example for
"how do I add a new voice command."

Only OPEN_APPLICATION does anything to the OS, and only for a fixed
whitelist. Voice/typed text is used purely as a *lookup key* into that
whitelist, never interpolated into a shell command, so input can't be
used to inject arbitrary commands.
"""

import platform
import subprocess
from datetime import datetime

from app.core.skill_registry import SkillRegistry

APP_LAUNCH_COMMANDS = {
    "chrome": {"Windows": "start chrome", "Darwin": 'open -a "Google Chrome"', "Linux": "google-chrome"},
    "browser": {"Windows": "start chrome", "Darwin": 'open -a "Safari"', "Linux": "xdg-open http://"},
    "notepad": {"Windows": "notepad", "Darwin": "open -a TextEdit", "Linux": "gedit"},
    "calculator": {"Windows": "calc", "Darwin": "open -a Calculator", "Linux": "gnome-calculator"},
}


def _open_application(text: str) -> "tuple[bool, str | None]":
    app = text[len("open "):].strip().lower()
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


def _greeting(_text: str) -> "tuple[bool, str | None]":
    return True, "Hello! How can I help?"


def _get_time(_text: str) -> "tuple[bool, str | None]":
    return True, f"It's {datetime.now().strftime('%I:%M %p')}."


def _make_list_skills_handler(registry: SkillRegistry):
    def handler(_text: str) -> "tuple[bool, str | None]":
        lines = [f"- {s.name}: {s.description}" for s in registry.list_skills()]
        return True, "Here's what I can do so far:\n" + "\n".join(lines)
    return handler


def register(registry: SkillRegistry) -> None:
    registry.register(
        name="Open Application",
        description='Launches Chrome, Notepad, or Calculator. Say "open <app>".',
        category="Computer Control",
        permission="low",
        matcher=lambda t: t.startswith("open "),
        handler=_open_application,
    )
    registry.register(
        name="Greeting",
        description="Says hello back.",
        category="Conversation",
        permission="low",
        matcher=lambda t: t in ("hello", "hi vector", "hey vector", "hi there"),
        handler=_greeting,
    )
    registry.register(
        name="Get Time",
        description="Tells you the current time.",
        category="Utility",
        permission="low",
        matcher=lambda t: "time" in t,
        handler=_get_time,
    )
    registry.register(
        name="List Skills",
        description="Lists everything Vector currently knows how to do.",
        category="Meta",
        permission="low",
        matcher=lambda t: t in ("what can you do", "what can you do?", "help", "list skills"),
        handler=_make_list_skills_handler(registry),
    )
