"""
app/plugins/voice_plugin.py

Registers the whole voice pipeline (microphone -> speech -> assistant
brain -> TTS) as a single discoverable capability. This is the
pattern every future capability (Vision, Tasks, Coding, ...) follows:
drop a Plugin subclass in app/plugins/, and AppManager.load_plugins()
finds and starts it automatically - nothing else needs to import it
by name.

Each service wires itself to the event bus in its own constructor, so
on_load() here is just "create the four objects" - the actual voice
pipeline (mic -> speech -> brain -> TTS -> orb) is entirely event-bus
wiring that lives inside those services, not here.
"""

from app.core.plugin_base import Plugin
from app.core.skill_registry import skill_registry
from app.services.speech_service import SpeechService
from app.services.microphone_service import MicrophoneService
from app.services.assistant_service import AssistantService
from app.services.tts_service import TTSService
from app.skills import core_skills


class VoicePlugin(Plugin):
    name = "voice"
    version = "0.2.0"

    def on_load(self, app_manager) -> None:
        core_skills.register(skill_registry)

        self.speech_service = SpeechService()
        self.microphone_service = MicrophoneService(self.speech_service)
        self.assistant_service = AssistantService()
        self.tts_service = TTSService()

    def on_unload(self) -> None:
        self.microphone_service.stop()
