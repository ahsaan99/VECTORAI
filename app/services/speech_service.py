"""
app/services/speech_service.py

Step 2.2 - Speech Recognition.
Pure conversion: audio in, text out. No microphone management, no
event bus, no UI - MicrophoneService owns the audio lifecycle and
calls into this.

Uses the SpeechRecognition package's Google Web Speech API (free,
no key needed, but requires internet). If SpeechRecognition isn't
installed, recognize() raises RuntimeError with an install hint so
the caller can surface it as a MIC_ERROR.
"""

try:
    import speech_recognition as sr
    HAS_SPEECH_RECOGNITION = True
except ImportError:
    HAS_SPEECH_RECOGNITION = False


class SpeechService:
    def recognize(self, audio) -> str:
        """audio is a speech_recognition.AudioData instance captured by
        MicrophoneService. Returns the recognized text, or raises."""
        if not HAS_SPEECH_RECOGNITION:
            raise RuntimeError(
                "SpeechRecognition is not installed (pip install SpeechRecognition)."
            )
        recognizer = sr.Recognizer()
        # Uses Google's free web speech endpoint - fine for development,
        # swap for a paid/offline engine (Whisper, Vosk, etc.) later.
        return recognizer.recognize_google(audio)
