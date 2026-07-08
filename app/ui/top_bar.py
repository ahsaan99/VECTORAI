"""
app/ui/top_bar.py

Top bar for the Vector AI Assistant window.
Shows the app name on the left, and the active user + live clock on the right.
"""

from PySide6.QtCore import Qt, QTimer, QTime
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel


class TopBar(QWidget):
    def __init__(self, user_name: str = "Boss", parent=None):
        super().__init__(parent)
        self.setObjectName("TopBar")
        self.setFixedHeight(56)

        self.user_name = user_name

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(12)

        # --- Left: app title ---
        self.title_label = QLabel("Vector AI")
        self.title_label.setObjectName("AppTitle")
        layout.addWidget(self.title_label)

        layout.addStretch()

        # --- Right: user + clock ---
        self.user_label = QLabel(f"👤 {self.user_name}")
        self.user_label.setObjectName("UserLabel")
        layout.addWidget(self.user_label)

        self.clock_label = QLabel("🕒 --:--")
        self.clock_label.setObjectName("ClockLabel")
        layout.addWidget(self.clock_label)

        self._start_clock()

    def _start_clock(self):
        self._update_clock()
        timer = QTimer(self)
        timer.timeout.connect(self._update_clock)
        timer.start(1000)  # update every second
        self._timer = timer  # keep a reference alive

    def _update_clock(self):
        now = QTime.currentTime().toString("h:mm AP")
        self.clock_label.setText(f"🕒 {now}")
