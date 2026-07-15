"""
app/services/tts_service.py

Step 2.4 - Text to Speech.

BUG FIX: the previous version kept one pyttsx3 engine created on the
main thread, then spawned a brand-new thread for every reply and
called that shared engine's say()/runAndWait() from whichever thread
happened to be running. pyttsx3's drivers (SAPI5 on Windows, NSSpeechSynthesizer
on macOS) are not safe to drive from a different thread than the one
that owns their internal run loop, and in practice that loop only
reliably completes once outside its original thread - so the first
reply spoke fine and every reply after it silently did nothing.

Fix: a single dedicated worker thread, started once, owns every
pyttsx3 call for the lifetime of the app. Requests are handed to it
through a queue rather than by spawning new threads. It also
re-initializes a fresh engine per utterance (cheap, and avoids a
second, unrelated class of "goes silent after N calls" pyttsx3 bugs
some driver versions have even within a single thread).

The orb's "speaking" duration is simulated from text length rather
than tied to the engine's completion callback - simpler, thread-safe,
and it means the visual works identically whether or not pyttsx3 (or
a working audio device) is even installed.
"""

import queue
import threading

from PySide6.QtCore import QTimer, QObject

from app.core.event_bus import event_bus
from app.core.events import AI_RESPONSE_READY, TTS_STARTED, TTS_FINISHED, ORB_SET_STATE
from app.core.settings import settings

try:
    import pyttsx3
    HAS_PYTTSX3 = True
except ImportError:
    HAS_PYTTSX3 = False


class TTSService(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._queue: "queue.Queue[str]" = queue.Queue()

        if HAS_PYTTSX3:
            self._worker = threading.Thread(target=self._worker_loop, daemon=True)
            self._worker.start()
        else:
            self._worker = None

        event_bus.subscribe(AI_RESPONSE_READY, self.speak)

    def speak(self, text: str) -> None:
        event_bus.publish(ORB_SET_STATE, "speaking")
        event_bus.publish(TTS_STARTED, text)

        if HAS_PYTTSX3:
            self._queue.put(text)

        # ~ reading speed, clamped to a sane range so short/long replies
        # both look reasonable on the orb regardless of real TTS timing.
        duration_ms = max(900, min(6000, len(text) * 55))
        QTimer.singleShot(duration_ms, self._finish)

    def _worker_loop(self) -> None:
        # Everything pyttsx3-related happens on this one thread, forever.
        while True:
            text = self._queue.get()
            try:
                engine = pyttsx3.init()
                engine.setProperty("rate", settings.get("voice.rate", 175))
                engine.setProperty("volume", settings.get("voice.volume", 1.0))
                engine.say(text)
                engine.runAndWait()
                engine.stop()
            except Exception:
                pass  # best-effort; the orb's timing doesn't depend on this

    def _finish(self) -> None:
        event_bus.publish(TTS_FINISHED)
        event_bus.publish(ORB_SET_STATE, "idle")
