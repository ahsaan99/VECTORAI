"""
app/ui/holo_background.py

Paints the "holographic projection" backdrop: a deep-space gradient,
a perspective grid floor that recedes toward a glowing horizon line,
and a drifting scan-line. Pure QPainter - no images required.
Sits behind all real UI content as the central widget's background.
"""

from PySide6.QtCore import QTimer, QRectF
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget


class HoloBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._phase = 0.0  # animates the grid + scanline drifting

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(50)  # ~20 fps, plenty for a subtle drift

    def _tick(self):
        self._phase = (self._phase + 0.01) % 1.0
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        horizon_y = h * 0.62

        # --- Deep space vertical gradient ---
        bg = QLinearGradient(0, 0, 0, h)
        bg.setColorAt(0.0, QColor("#0a0c14"))
        bg.setColorAt(0.55, QColor("#0d111c"))
        bg.setColorAt(1.0, QColor("#05070c"))
        painter.fillRect(self.rect(), bg)

        # --- Horizon glow ---
        glow = QRadialGradient(w / 2, horizon_y, w * 0.6)
        glow.setColorAt(0.0, QColor(0, 229, 255, 55))
        glow.setColorAt(0.5, QColor(0, 229, 255, 18))
        glow.setColorAt(1.0, QColor(0, 229, 255, 0))
        painter.fillRect(QRectF(0, horizon_y - 140, w, 280), glow)

        # --- Horizon line ---
        pen = QPen(QColor(0, 229, 255, 160))
        pen.setWidthF(1.4)
        painter.setPen(pen)
        painter.drawLine(0, int(horizon_y), w, int(horizon_y))

        # --- Perspective floor grid (below horizon) ---
        vanish_x = w / 2
        n_rays = 14
        for i in range(n_rays + 1):
            t = i / n_rays
            x_bottom = t * w
            pen = QPen(QColor(0, 229, 255, 30))
            pen.setWidthF(1.0)
            painter.setPen(pen)
            painter.drawLine(int(x_bottom), h, int(vanish_x), int(horizon_y))

        n_rungs = 9
        for j in range(1, n_rungs + 1):
            drift = (j / n_rungs + self._phase) % 1.0
            eased = drift ** 2.2
            y = h - eased * (h - horizon_y)
            alpha = max(10, int(70 * (1 - eased)))
            pen = QPen(QColor(0, 229, 255, alpha))
            pen.setWidthF(1.0)
            painter.setPen(pen)
            half_width = (w / 2) * (1 - eased * 0.85)
            painter.drawLine(int(vanish_x - half_width), int(y),
                              int(vanish_x + half_width), int(y))

        # --- Faint magenta accent glow, upper corner ---
        accent = QRadialGradient(w * 0.85, h * 0.08, w * 0.35)
        accent.setColorAt(0.0, QColor(255, 0, 229, 22))
        accent.setColorAt(1.0, QColor(255, 0, 229, 0))
        painter.fillRect(self.rect(), accent)

        # --- Drifting scanline ---
        scan_y = self._phase * h
        scan_pen = QPen(QColor(0, 229, 255, 20))
        scan_pen.setWidthF(2.0)
        painter.setPen(scan_pen)
        painter.drawLine(0, int(scan_y), w, int(scan_y))

        painter.end()
