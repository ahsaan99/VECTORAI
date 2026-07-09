"""
app/services/tts_service.py

Step 2.4 - Text to Speech.
Subscribes to AI_RESPONSE_READY, drives the orb Thinking -> Speaking
-> Idle transition, and (if pyttsx3 is installed) actually speaks the
reply on a background thread.

The orb's "speaking" duration is simulated from text length rather
than tied to the real TTS engine's completion callback - simpler and
thread-safe, and it means the visual works identically whether or not
pyttsx3 is installed. Real audio playback (when available) just runs
alongside it, best-effort.
"""

import threading

from PySide6.QtCore import QTimer, QObject

from app.core.event_bus import event_bus
from app.core.events import AI_RESPONSE_READY, TTS_STARTED, TTS_FINISHED, ORB_SET_STATE

try:
    import pyttsx3
    HAS_PYTTSX3 = True
except ImportError:
    HAS_PYTTSX3 = False


class TTSService(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._engine = None
        if HAS_PYTTSX3:
            try:
                self._engine = pyttsx3.init()
            except Exception:
                self._engine = None  # e.g. no audio backend available

        event_bus.subscribe(AI_RESPONSE_READY, self.speak)

    def speak(self, text: str) -> None:
        event_bus.publish(ORB_SET_STATE, "speaking")
        event_bus.publish(TTS_STARTED, text)

        if self._engine is not None:
            threading.Thread(target=self._speak_real, args=(text,), daemon=True).start()

        # ~ reading speed, clamped to a sane range so short/long replies
        # both look reasonable on the orb.
        duration_ms = max(900, min(6000, len(text) * 55))
        QTimer.singleShot(duration_ms, self._finish)

    def _speak_real(self, text: str) -> None:
        try:
            self._engine.say(text)
            self._engine.runAndWait()
        except Exception:
            pass  # best-effort; the visual doesn't depend on this succeeding

    def _finish(self) -> None:
        event_bus.publish(TTS_FINISHED)
        event_bus.publish(ORB_SET_STATE, "idle")
