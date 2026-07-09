"""
app/ui/chat_area.py

Center chat area. Messages now flow through the real assistant
pipeline: typing a message publishes VOICE_TEXT_RECEIVED - the exact
same event a real microphone transcription fires - so typed chat and
spoken commands are handled by AssistantService identically. This
view just displays whatever the bus tells it happened; it never talks
to the assistant directly.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QLineEdit, QPushButton, QLabel
)

from app.ui.effects import add_glow
from app.ui.orb_widget import OrbWidget, STATE_CONFIG
from app.core.event_bus import event_bus
from app.core.events import VOICE_TEXT_RECEIVED, AI_RESPONSE_READY


class ChatArea(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ChatArea")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(10)

        header_row = QHBoxLayout()
        header_row.setSpacing(10)

        header = QLabel("CHAT")
        header.setObjectName("SectionTitle")
        header_row.addWidget(header)
        header_row.addStretch(1)

        # Small orb + status, synced with the Home page orb via the
        # shared event bus - no direct reference between the two.
        self.mini_orb = OrbWidget(diameter=40)
        header_row.addWidget(self.mini_orb, alignment=Qt.AlignVCenter)
        self.mini_status = QLabel(STATE_CONFIG["idle"]["status_text"])
        self.mini_status.setObjectName("StatLabel")
        self.mini_orb.state_changed.connect(
            lambda s: self.mini_status.setText(STATE_CONFIG[s]["status_text"])
        )
        header_row.addWidget(self.mini_status, alignment=Qt.AlignVCenter)

        layout.addLayout(header_row)

        self.message_list = QListWidget()
        self.message_list.setObjectName("MessageList")
        add_glow(self.message_list, color="#00e5ff", blur=18)
        layout.addWidget(self.message_list, stretch=1)

        input_row = QHBoxLayout()
        input_row.setSpacing(8)

        self.input_box = QLineEdit()
        self.input_box.setObjectName("ChatInput")
        self.input_box.setPlaceholderText("Type a message to Vector...")
        self.input_box.returnPressed.connect(self._on_send)
        input_row.addWidget(self.input_box, stretch=1)

        self.send_button = QPushButton("SEND")
        self.send_button.setObjectName("SendButton")
        self.send_button.clicked.connect(self._on_send)
        add_glow(self.send_button, color="#ff00e5", blur=16)
        input_row.addWidget(self.send_button)

        layout.addLayout(input_row)

        event_bus.subscribe(VOICE_TEXT_RECEIVED, lambda text: self._add_message("You", text))
        event_bus.subscribe(AI_RESPONSE_READY, lambda text: self._add_message("Vector", text))

        self._add_message(
            "Vector",
            "Hi! Try typing \"open chrome\", \"hello\", or \"what time is it\" — "
            "or use the mic on the Home page.",
        )

    def _on_send(self):
        text = self.input_box.text().strip()
        if not text:
            return
        event_bus.publish(VOICE_TEXT_RECEIVED, text)
        self.input_box.clear()

    def _add_message(self, sender: str, text: str):
        item = QListWidgetItem(f"{sender}: {text}")
        self.message_list.addItem(item)
        self.message_list.scrollToBottom()

