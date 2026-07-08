"""
app/ui/voice_page.py

The primary "voice assistant" screen — replaces a plain chat list with a
holographic orb, live waveform, and a floating glass transcript panel.

This is UI-only: clicking the mic button cycles idle -> listening ->
speaking -> idle on a timer, purely to demonstrate the visual states.
Wire it to real speech input/output later by calling set_state(...)
and set_transcript(...) from your voice/vision backend.
"""

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGraphicsDropShadowEffect, QSizePolicy
)
from PySide6.QtGui import QColor

from app.ui.holo_background import HoloBackground
from app.ui.voice_orb import VoiceOrb
from app.ui.waveform import Waveform

STATUS_TEXT = {
    "idle": "Say “Hey Vector” to begin",
    "listening": "Listening…",
    "speaking": "Responding…",
}


class VoicePage(QWidget):
    state_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("VoicePage")

        # Background grid fills the whole page; everything else floats above it.
        self.background = HoloBackground(self)

        overlay = QVBoxLayout(self)
        overlay.setContentsMargins(0, 0, 0, 0)
        overlay.setSpacing(0)

        content = QWidget()
        content.setObjectName("VoicePageContent")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(40, 30, 40, 30)
        content_layout.setSpacing(18)
        content_layout.addStretch(2)

        # --- Status text ---
        self.status_label = QLabel(STATUS_TEXT["idle"])
        self.status_label.setObjectName("HoloStatus")
        self.status_label.setAlignment(Qt.AlignCenter)
        self._glow_label(self.status_label, QColor(64, 220, 255))
        content_layout.addWidget(self.status_label)

        # --- Orb ---
        orb_row = QHBoxLayout()
        orb_row.addStretch()
        self.orb = VoiceOrb()
        orb_row.addWidget(self.orb)
        orb_row.addStretch()
        content_layout.addLayout(orb_row)

        # --- Waveform ---
        self.waveform = Waveform()
        self.waveform.setMaximumWidth(560)
        wave_row = QHBoxLayout()
        wave_row.addStretch()
        wave_row.addWidget(self.waveform)
        wave_row.addStretch()
        content_layout.addLayout(wave_row)

        # --- Mic button ---
        self.mic_button = QPushButton("🎤")
        self.mic_button.setObjectName("MicButton")
        self.mic_button.setFixedSize(64, 64)
        self.mic_button.setCursor(Qt.PointingHandCursor)
        self.mic_button.clicked.connect(self._on_mic_clicked)
        self._glow_widget(self.mic_button, QColor(64, 220, 255), radius=30)

        mic_row = QHBoxLayout()
        mic_row.addStretch()
        mic_row.addWidget(self.mic_button)
        mic_row.addStretch()
        content_layout.addLayout(mic_row)

        content_layout.addStretch(1)

        # --- Transcript glass panel ---
        self.transcript_panel = QLabel(
            "Your conversation will appear here — as translucent HUD cards, "
            "not a chat log."
        )
        self.transcript_panel.setObjectName("TranscriptPanel")
        self.transcript_panel.setWordWrap(True)
        self.transcript_panel.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.transcript_panel.setMinimumHeight(70)
        self.transcript_panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        content_layout.addWidget(self.transcript_panel)

        overlay.addWidget(content)

        # Background sits behind content; keep it resized to match.
        self.background.lower()

    # ---- Public API -----------------------------------------------------

    def set_state(self, state: str):
        self.orb.set_state(state)
        self.waveform.set_state(state)
        self.status_label.setText(STATUS_TEXT.get(state, ""))
        self.state_changed.emit(state)

    def set_transcript(self, text: str):
        self.transcript_panel.setText(text)

    # ---- Demo interaction (replace with real voice pipeline) --------------

    def _on_mic_clicked(self):
        if self.orb.state() == "idle":
            self.set_state("listening")
            self.set_transcript("🎧 Listening for your command…")
            QTimer.singleShot(2200, self._simulate_thinking)
        else:
            self.set_state("idle")
            self.set_transcript(
                "Your conversation will appear here — as translucent HUD cards, "
                "not a chat log."
            )

    def _simulate_thinking(self):
        if self.orb.state() != "listening":
            return
        self.set_state("speaking")
        self.set_transcript("🗣 Vector: Here's what I found for you…")
        QTimer.singleShot(2200, lambda: self.set_state("idle"))

    # ---- Layout ---------------------------------------------------------

    def resizeEvent(self, event):
        self.background.setGeometry(self.rect())
        super().resizeEvent(event)

    # ---- Helpers ---------------------------------------------------------

    @staticmethod
    def _glow_label(label: QLabel, color: QColor):
        effect = QGraphicsDropShadowEffect(label)
        effect.setBlurRadius(24)
        effect.setOffset(0, 0)
        effect.setColor(color)
        label.setGraphicsEffect(effect)

    @staticmethod
    def _glow_widget(widget: QWidget, color: QColor, radius: int = 24):
        effect = QGraphicsDropShadowEffect(widget)
        effect.setBlurRadius(radius)
        effect.setOffset(0, 0)
        effect.setColor(color)
        widget.setGraphicsEffect(effect)
