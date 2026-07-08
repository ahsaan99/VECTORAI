"""
app/ui/voice_orb.py

The centerpiece: an animated holographic orb, painted by hand with
QPainter (no 3D engine needed). It fakes depth using:
  - tilted (squashed) rotating rings, like a disc seen at an angle
  - a glowing radial core with a bright highlight
  - orbiting particles that move along elliptical paths

Call set_state("idle" | "listening" | "speaking") to recolor and change
animation intensity based on what the assistant is doing.
"""

import math

from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QPainter, QPen, QRadialGradient, QColor
from PySide6.QtWidgets import QWidget, QGraphicsDropShadowEffect

from app.ui.holo_colors import STATE_COLORS, WHITE_GLOW


class VoiceOrb(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(260, 260)

        self._angle = 0.0
        self._pulse = 0.0
        self._state = "idle"
        self._intensity = 0.35  # 0..1, drives ring/particle activity

        # Outer soft blur glow around the whole widget
        glow = QGraphicsDropShadowEffect(self)
        glow.setBlurRadius(60)
        glow.setOffset(0, 0)
        glow.setColor(QColor(64, 220, 255, 160))
        self.setGraphicsEffect(glow)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(16)  # ~60fps

    # ---- Public API -----------------------------------------------------

    def set_state(self, state: str):
        if state not in STATE_COLORS:
            return
        self._state = state
        self._intensity = {"idle": 0.35, "listening": 1.0, "speaking": 0.8}[state]

    def state(self) -> str:
        return self._state

    # ---- Animation --------------------------------------------------------

    def _tick(self):
        self._angle = (self._angle + 1.4) % 360
        self._pulse = (self._pulse + 0.05) % (2 * math.pi)
        self.update()

    # ---- Painting -----------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        cx, cy = self.width() / 2, self.height() / 2
        base_r = min(self.width(), self.height()) * 0.30

        color = STATE_COLORS[self._state]
        pulse_scale = 1.0 + 0.06 * math.sin(self._pulse) * (0.5 + self._intensity)

        self._draw_rings(painter, cx, cy, base_r * pulse_scale, color)
        self._draw_particles(painter, cx, cy, base_r * pulse_scale, color)
        self._draw_core(painter, cx, cy, base_r * 0.62 * pulse_scale, color)

    def _draw_rings(self, painter, cx, cy, r, color):
        """Tilted, rotating elliptical rings to suggest a 3D disc."""
        ring_specs = [
            (1.0, 0.34, 0.9, 2.2),
            (1.35, 0.30, 0.55, 1.4),
            (1.65, 0.22, 0.32, 1.0),
        ]
        for i, (scale, squash, opacity, width) in enumerate(ring_specs):
            painter.save()
            painter.translate(cx, cy)
            rot = self._angle * (1 if i % 2 == 0 else -1) * (1 + i * 0.3)
            painter.rotate(rot)

            pen_color = QColor(color)
            pen_color.setAlphaF(opacity * (0.5 + 0.5 * self._intensity))
            pen = QPen(pen_color)
            pen.setWidthF(width)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)

            rx = r * scale
            ry = r * scale * squash
            painter.drawEllipse(QPointF(0, 0), rx, ry)
            painter.restore()

    def _draw_particles(self, painter, cx, cy, r, color):
        """Small glowing dots orbiting the core on tilted ellipses."""
        n = 10
        for i in range(n):
            phase = self._angle * math.pi / 180.0 * 1.6 + (2 * math.pi * i / n)
            orbit_r_x = r * 1.5
            orbit_r_y = r * 1.5 * 0.28
            x = cx + orbit_r_x * math.cos(phase)
            y = cy + orbit_r_y * math.sin(phase)

            # Fake depth: particles "behind" the core (sin negative) are
            # smaller and dimmer than particles "in front".
            depth = (math.sin(phase) + 1) / 2  # 0..1
            size = 2.0 + 3.0 * depth
            alpha = 60 + int(150 * depth * (0.4 + 0.6 * self._intensity))

            dot_color = QColor(color)
            dot_color.setAlpha(min(alpha, 255))
            painter.setPen(Qt.NoPen)
            painter.setBrush(dot_color)
            painter.drawEllipse(QPointF(x, y), size, size)

    def _draw_core(self, painter, cx, cy, r, color):
        """Glowing sphere at the center with a bright highlight."""
        grad = QRadialGradient(cx - r * 0.25, cy - r * 0.3, r * 1.6)
        bright = QColor(WHITE_GLOW)
        bright.setAlpha(230)
        mid = QColor(color)
        mid.setAlpha(220)
        edge = QColor(color)
        edge.setAlpha(0)

        grad.setColorAt(0.0, bright)
        grad.setColorAt(0.35, mid)
        grad.setColorAt(1.0, edge)

        painter.setPen(Qt.NoPen)
        painter.setBrush(grad)
        painter.drawEllipse(QPointF(cx, cy), r, r)
