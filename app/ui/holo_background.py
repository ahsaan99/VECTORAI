"""
app/ui/holo_background.py

Custom-painted background: a dark vignette over a faint perspective grid,
like a holographic projection floor. Used behind the voice orb to give
depth without needing a real 3D/OpenGL stack.
"""

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPen, QRadialGradient, QLinearGradient, QColor
from PySide6.QtWidgets import QWidget

from app.ui.holo_colors import BG_DEEP, GRID_LINE, CYAN_SOFT


class HoloBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._offset = 0.0

        # Slowly scroll the grid to sell the "alive hologram" feel.
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(40)

    def _tick(self):
        self._offset = (self._offset + 0.6) % 40
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()

        # Deep space base
        painter.fillRect(self.rect(), BG_DEEP)

        # Soft radial glow near the center/lower area (where the orb sits)
        glow = QRadialGradient(w * 0.5, h * 0.62, max(w, h) * 0.55)
        glow.setColorAt(0.0, CYAN_SOFT)
        glow.setColorAt(1.0, BG_DEEP)
        painter.fillRect(self.rect(), glow)

        # Perspective floor grid (horizontal lines converging toward a
        # horizon, vertical lines fanning out slightly)
        horizon_y = h * 0.42
        floor_h = h - horizon_y

        pen = QPen(GRID_LINE)
        pen.setWidthF(1.0)
        painter.setPen(pen)

        # Horizontal lines, denser near the horizon, spaced out lower down
        n_lines = 14
        for i in range(n_lines):
            t = (i + (self._offset / 40.0)) / n_lines
            t = t % 1.0
            y = horizon_y + (t ** 2) * floor_h
            if y > h:
                continue
            painter.drawLine(0, int(y), w, int(y))

        # Vertical fan lines from a vanishing point above the horizon
        vanish_x, vanish_y = w * 0.5, horizon_y - h * 0.15
        n_verticals = 16
        for i in range(n_verticals + 1):
            t = i / n_verticals
            x_bottom = t * w
            painter.drawLine(int(vanish_x), int(vanish_y), int(x_bottom), h)

        # Top vignette so the grid fades into darkness up top
        transparent = QColor(BG_DEEP)
        transparent.setAlpha(0)
        vgrad = QLinearGradient(0, 0, 0, horizon_y)
        vgrad.setColorAt(0.0, BG_DEEP)
        vgrad.setColorAt(1.0, transparent)
        painter.fillRect(0, 0, w, int(horizon_y), vgrad)
