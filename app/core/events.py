"""
app/core/events.py

Named event constants for the event bus, so publishers and subscribers
never have to agree on a magic string by coincidence.
"""

# --- Orb / assistant presence state ---
ORB_SET_STATE = "orb.set_state"   # payload: state str -> "idle" | "listening" | "thinking" | "speaking"

# --- Microphone lifecycle ---
MIC_START_REQUESTED = "mic.start_requested"   # UI -> MicrophoneService
MIC_STOP_REQUESTED = "mic.stop_requested"     # UI -> MicrophoneService
MIC_STARTED = "mic.started"
MIC_STOPPED = "mic.stopped"
MIC_ERROR = "mic.error"                       # payload: message str

# --- Speech -> text -> AI reply ---
VOICE_TEXT_RECEIVED = "voice.text_received"   # payload: text str (from mic OR typed chat)
AI_RESPONSE_READY = "ai.response_ready"       # payload: text str

# --- Text to speech ---
TTS_STARTED = "tts.started"                   # payload: text str
TTS_FINISHED = "tts.finished"

# --- Settings ---
SETTINGS_CHANGED = "settings.changed"         # payload: dotted_key str, value
