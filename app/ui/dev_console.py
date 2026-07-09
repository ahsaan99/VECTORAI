"""
app/ui/dev_console.py

Hidden developer panel, toggled with F12. Subscribes to *every* event
on the bus (via event_bus.subscribe_all) and prints a timestamped log
line for each one - so as Voice, Vision, Tasks, etc. get built, this
console needs zero changes to start showing their traffic too.

Lives as a free-floating child of MainWindow (not part of the normal
layout) so it can slide in as an overlay without disturbing the rest
of the UI. MainWindow is responsible for positioning/resizing it and
routing the F12 key press to toggle().
"""

import time

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPlainTextEdit

from app.core.event_bus import event_bus


class DevConsole(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("DevConsole")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 12)
        layout.setSpacing(6)

        title = QLabel("DEVELOPER CONSOLE  —  F12 to toggle")
        title.setObjectName("DevConsoleTitle")
        layout.addWidget(title)

        self.log_view = QPlainTextEdit()
        self.log_view.setObjectName("DevConsoleLog")
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(500)  # don't grow forever
        layout.addWidget(self.log_view, stretch=1)

        self.hide()
        event_bus.subscribe_all(self._on_event)

    def toggle(self) -> None:
        self.setVisible(not self.isVisible())
        if self.isVisible():
            self.raise_()

    def _on_event(self, event_name: str, args: tuple, kwargs: dict) -> None:
        ts = time.strftime("%H:%M:%S")
        parts = [repr(a) for a in args] + [f"{k}={v!r}" for k, v in kwargs.items()]
        payload = ", ".join(parts)
        line = f"[{ts}] {event_name}"
        if payload:
            line += f"   ({payload})"
        self.log_view.appendPlainText(line)
