"""
app/ui/chat_area.py

Center chat area. Purely visual for now - no AI wiring.
Displays messages in a scrollable list and has a text input + send button
that simply echoes into the list, so the UI is fully interactive/testable
before any real backend is connected. Message panel and input glow like
holographic glass.
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QLineEdit, QPushButton, QLabel
)

from app.ui.effects import add_glow


class ChatArea(QWidget):
    message_sent = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ChatArea")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(10)

        header = QLabel("CHAT")
        header.setObjectName("SectionTitle")
        layout.addWidget(header)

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

        self._add_message("Vector", "Hi! I'm the UI shell — no AI wired up yet.")

    def _on_send(self):
        text = self.input_box.text().strip()
        if not text:
            return
        self._add_message("You", text)
        self.message_sent.emit(text)
        self.input_box.clear()

    def _add_message(self, sender: str, text: str):
        item = QListWidgetItem(f"{sender}: {text}")
        self.message_list.addItem(item)
        self.message_list.scrollToBottom()
