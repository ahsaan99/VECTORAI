"""
app/ui/waveform.py

A row of animated bars like a voice waveform / equalizer.
No real audio input yet — amplitudes are procedurally animated so the
UI already feels alive; swap `_next_amplitudes()` for real mic levels later.
"""

import math
import random

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QColor, QLinearGradient
from PySide6.QtWidgets import QWidget

from app.ui.holo_colors import STATE_COLORS


class Waveform(QWidget):
    def __init__(self, bar_count: int = 40, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(70)
        self._bar_count = bar_count
        self._levels = [0.15] * bar_count
        self._targets = [0.15] * bar_count
        self._phase = 0.0
        self._state = "idle"

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(45)

    def set_state(self, state: str):
        self._state = state

    def _tick(self):
        self._phase += 0.25

        amplitude = {"idle": 0.12, "listening": 0.9, "speaking": 0.65}.get(
            self._state, 0.3
        )

        for i in range(self._bar_count):
            # Combine a traveling sine wave with light randomness so bars
            # look reactive rather than mechanically uniform.
            wave = math.sin(self._phase + i * 0.35)
            noise = random.uniform(-0.15, 0.15) if self._state != "idle" else 0.02
            target = max(0.05, amplitude * (0.5 + 0.5 * wave) + noise)
            self._targets[i] = target
            # Ease toward target for smooth motion
            self._levels[i] += (self._targets[i] - self._levels[i]) * 0.3

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        color = STATE_COLORS.get(self._state, STATE_COLORS["idle"])

        gap = 4
        bar_w = max(2.0, (w - gap * (self._bar_count - 1)) / self._bar_count)

        grad = QLinearGradient(0, 0, 0, h)
        top_color = QColor(color)
        top_color.setAlpha(230)
        bottom_color = QColor(color)
        bottom_color.setAlpha(60)
        grad.setColorAt(0.0, top_color)
        grad.setColorAt(1.0, bottom_color)

        painter.setPen(Qt.NoPen)
        painter.setBrush(grad)

        for i, level in enumerate(self._levels):
            bar_h = level * h
            x = i * (bar_w + gap)
            y = (h - bar_h) / 2
            painter.drawRoundedRect(x, y, bar_w, bar_h, bar_w / 2, bar_w / 2)
