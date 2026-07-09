"""
app/services/microphone_service.py

Step 2.1 - Microphone Service.
Owns the microphone lifecycle only: start listening, stop listening,
emit MIC_STARTED / MIC_STOPPED / MIC_ERROR. It does NOT do speech
recognition itself - it hands captured audio to a SpeechService and
only republishes the resulting text as VOICE_TEXT_RECEIVED.

Capture runs on a background thread (blocking mic I/O would freeze the
UI). Results are handed back through a thread-safe queue and drained
by a QTimer on the main thread, so every event_bus.publish() call here
happens on the GUI thread - safe for subscribers that touch widgets.

Starts/stops in response to MIC_START_REQUESTED / MIC_STOP_REQUESTED
on the bus rather than exposing start()/stop() as the "real" API, so
the UI never holds a direct reference to this service.
"""

import queue
import threading

from PySide6.QtCore import QTimer, QObject

from app.core.event_bus import event_bus
from app.core.events import (
    MIC_START_REQUESTED, MIC_STOP_REQUESTED,
    MIC_STARTED, MIC_STOPPED, MIC_ERROR,
    VOICE_TEXT_RECEIVED, ORB_SET_STATE,
)

try:
    import speech_recognition as sr
    HAS_SPEECH_RECOGNITION = True
except ImportError:
    HAS_SPEECH_RECOGNITION = False


class MicrophoneService(QObject):
    def __init__(self, speech_service, parent=None):
        super().__init__(parent)
        self.speech_service = speech_service
        self._running = False
        self._thread: threading.Thread | None = None
        self._queue: "queue.Queue[tuple[str, str]]" = queue.Queue()

        self._poll_timer = QTimer(self)
        self._poll_timer.timeout.connect(self._drain_queue)
        self._poll_timer.start(150)

        event_bus.subscribe(MIC_START_REQUESTED, self.start)
        event_bus.subscribe(MIC_STOP_REQUESTED, self.stop)

    def start(self) -> None:
        if self._running:
            return
        if not HAS_SPEECH_RECOGNITION:
            event_bus.publish(
                MIC_ERROR,
                "SpeechRecognition/PyAudio not installed - install "
                "requirements.txt for real mic input, or just type in "
                "the chat box; it goes through the same assistant pipeline.",
            )
            return

        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
        event_bus.publish(MIC_STARTED)
        event_bus.publish(ORB_SET_STATE, "listening")

    def stop(self) -> None:
        if not self._running:
            return
        self._running = False
        event_bus.publish(MIC_STOPPED)
        event_bus.publish(ORB_SET_STATE, "idle")

    # --- background thread ---
    def _listen_loop(self) -> None:
        recognizer = sr.Recognizer()
        try:
            microphone = sr.Microphone()
        except Exception as exc:
            self._queue.put(("error", f"No usable microphone found: {exc}"))
            self._running = False
            return

        try:
            with microphone as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                while self._running:
                    try:
                        audio = recognizer.listen(source, timeout=4, phrase_time_limit=8)
                    except sr.WaitTimeoutError:
                        continue
                    except Exception as exc:
                        self._queue.put(("error", str(exc)))
                        continue

                    try:
                        text = self.speech_service.recognize(audio)
                        self._queue.put(("text", text))
                    except sr.UnknownValueError:
                        continue  # heard something, couldn't parse it - not an error
                    except Exception as exc:
                        self._queue.put(("error", str(exc)))
        except Exception as exc:
            self._queue.put(("error", f"Microphone stream error: {exc}"))

    # --- main thread ---
    def _drain_queue(self) -> None:
        while not self._queue.empty():
            kind, payload = self._queue.get()
            if kind == "text":
                event_bus.publish(VOICE_TEXT_RECEIVED, payload)
            elif kind == "error":
                event_bus.publish(MIC_ERROR, payload)
