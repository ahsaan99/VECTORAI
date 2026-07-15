"""
app/services/assistant_service.py

Step 2.3 - AI Brain.
Every command now goes through the shared skill_registry rather than
a hardcoded if/elif chain: AssistantService only asks "does any
registered skill want this text?" It has no idea what skills exist -
Vision, Gesture, Coding, etc. can each register their own later with
zero changes here. See app/core/skill_registry.py and
app/skills/core_skills.py.

Subscribes to VOICE_TEXT_RECEIVED (mic input OR typed chat - same
event either way) and publishes AI_RESPONSE_READY. No UI code here.
"""

from PySide6.QtCore import QTimer, QObject

from app.core.event_bus import event_bus
from app.core.events import VOICE_TEXT_RECEIVED, AI_RESPONSE_READY, ORB_SET_STATE
from app.core.skill_registry import skill_registry


class AssistantService(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        event_bus.subscribe(VOICE_TEXT_RECEIVED, self.handle_text)

    def handle_text(self, text: str) -> None:
        event_bus.publish(ORB_SET_STATE, "thinking")
        # Small artificial delay so "Processing..." is visible even for
        # instant rule-based replies - a real LLM call would naturally
        # take this long or more.
        QTimer.singleShot(500, lambda: self._process(text))

    def _process(self, text: str) -> None:
        skill = skill_registry.find(text)
        if skill is not None:
            success, message = skill.handler(text)
            reply = message or ("Done." if success else "Something went wrong.")
        else:
            reply = 'I\'m not sure how to help with that yet. Try "what can you do".'
        event_bus.publish(AI_RESPONSE_READY, reply)
