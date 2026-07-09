"""
app/ui/home_page.py

Home / dashboard page. Centerpiece is the big animated orb with a
status label beneath it, a real mic toggle, and a row of manual
orb-state demo buttons for testing without a microphone.

Everything here talks to the rest of the app only through the event
bus - this page has no reference to MicrophoneService, AssistantService,
or any other service.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton

from app.ui.orb_widget import OrbWidget, STATE_CONFIG
from app.core.event_bus import event_bus
from app.core.events import (
    ORB_SET_STATE, MIC_START_REQUESTED, MIC_STOP_REQUESTED,
    MIC_STARTED, MIC_STOPPED, MIC_ERROR,
)


class HomePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("HomePage")
        self._listening = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 30, 20, 30)
        layout.setSpacing(4)
        layout.addStretch(1)

        self.orb = OrbWidget(diameter=220)
        layout.addWidget(self.orb, alignment=Qt.AlignCenter)

        self.status_label = QLabel(STATE_CONFIG["idle"]["status_text"])
        self.status_label.setObjectName("OrbStatusLabel")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label, alignment=Qt.AlignCenter)
        self.orb.state_changed.connect(self._on_state_changed)

        self.hint = QLabel("SAY OR TYPE A COMMAND — TRY \"OPEN CHROME\" OR \"HELLO\"")
        self.hint.setObjectName("OrbHint")
        self.hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.hint, alignment=Qt.AlignCenter)

        layout.addSpacing(14)

        # --- Real mic toggle ---
        mic_row = QHBoxLayout()
        mic_row.addStretch(1)
        self.mic_button = QPushButton("🎤  START LISTENING")
        self.mic_button.setObjectName("DemoButton")
        self.mic_button.setCursor(Qt.PointingHandCursor)
        self.mic_button.clicked.connect(self._toggle_mic)
        mic_row.addWidget(self.mic_button)
        mic_row.addStretch(1)
        layout.addLayout(mic_row)

        layout.addSpacing(14)

        # --- Manual orb-state demo buttons (no mic required) ---
        demo_label = QLabel("MANUAL ORB TEST")
        demo_label.setObjectName("StatLabel")
        demo_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(demo_label, alignment=Qt.AlignCenter)

        demo_row = QHBoxLayout()
        demo_row.setSpacing(10)
        demo_row.addStretch(1)
        for state_key in ("idle", "listening", "thinking", "speaking"):
            btn = QPushButton(state_key.upper())
            btn.setObjectName("DemoButton")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _checked, s=state_key: event_bus.publish(ORB_SET_STATE, s))
            demo_row.addWidget(btn)
        demo_row.addStretch(1)
        layout.addLayout(demo_row)

        layout.addStretch(2)

        event_bus.subscribe(MIC_STARTED, self._on_mic_started)
        event_bus.subscribe(MIC_STOPPED, self._on_mic_stopped)
        event_bus.subscribe(MIC_ERROR, self._on_mic_error)

    def _on_state_changed(self, state: str):
        self.status_label.setText(STATE_CONFIG[state]["status_text"])

    def _toggle_mic(self):
        if self._listening:
            event_bus.publish(MIC_STOP_REQUESTED)
        else:
            event_bus.publish(MIC_START_REQUESTED)

    def _on_mic_started(self):
        self._listening = True
        self.mic_button.setText("🎤  STOP LISTENING")
        self.hint.setText("LISTENING — SAY A COMMAND")

    def _on_mic_stopped(self):
        self._listening = False
        self.mic_button.setText("🎤  START LISTENING")
        self.hint.setText("SAY OR TYPE A COMMAND — TRY \"OPEN CHROME\" OR \"HELLO\"")

    def _on_mic_error(self, message: str):
        self._listening = False
        self.mic_button.setText("🎤  START LISTENING")
        self.hint.setText(message)
