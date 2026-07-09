"""
app/ui/orb_widget.py

The animated AI-core orb - Vector's visual identity. Hand-painted with
QPainter (radial gradients + rotating glow rings + a soft outer bloom)
to fake the "3D holographic sphere" look without needing an OpenGL/3D
stack.

Decoupled from whoever controls it: it only reacts to
Events.ORB_SET_STATE on the shared event bus, so a future VoiceService
can drive it (`event_bus.publish(Events.ORB_SET_STATE, "listening")`)
without importing this widget at all. Multiple OrbWidget instances
(e.g. a big one on Home, a small one in a header) all stay in sync
automatically because they all listen to the same bus.

States:
    idle       -> gentle cyan breathing pulse.        "Ready."
    listening  -> brighter, faster, wider pulse.       "Listening..."
    thinking   -> color cycles cyan <-> magenta,
                  rings spin fast.                     "Processing..."
    speaking   -> amber, with expanding ripple rings.  "Speaking..."
"""

import math

from PySide6.QtCore import Qt, QTimer, Signal, QRectF
from PySide6.QtGui import QPainter, QColor, QRadialGradient, QPen
from PySide6.QtWidgets import QWidget

from app.core.event_bus import event_bus
from app.core.events import ORB_SET_STATE

STATE_CONFIG = {
    "idle": {
        "color": (0, 229, 255),
        "pulse_speed": 1.0,
        "pulse_amplitude": 0.05,
        "ring_speed": 0.15,
        "ripples": False,
        "status_text": "Ready.",
    },
    "listening": {
        "color": (0, 255, 170),
        "pulse_speed": 2.6,
        "pulse_amplitude": 0.16,
        "ring_speed": 0.9,
        "ripples": False,
        "status_text": "Listening...",
    },
    "thinking": {
        "color": None,  # cycles hue, computed each frame
        "pulse_speed": 1.6,
        "pulse_amplitude": 0.08,
        "ring_speed": 2.2,
        "ripples": False,
        "status_text": "Processing...",
    },
    "speaking": {
        "color": (255, 176, 32),
        "pulse_speed": 3.4,
        "pulse_amplitude": 0.10,
        "ring_speed": 0.6,
        "ripples": True,
        "status_text": "Speaking...",
    },
}


class OrbWidget(QWidget):
    state_changed = Signal(str)  # emits the new state key

    def __init__(self, diameter: int = 220, sync_with_bus: bool = True, parent=None):
        super().__init__(parent)
        self._diameter = diameter
        # Extra room around the sphere for the glow/rings to breathe in.
        self.setFixedSize(int(diameter * 1.5), int(diameter * 1.5))

        self.state = "idle"
        self._t = 0.0          # drives pulse + hue cycling
        self._rotation = 0.0   # drives ring rotation, degrees

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(30)  # ~33 fps

        if sync_with_bus:
            event_bus.subscribe(ORB_SET_STATE, self.set_state)

    def set_state(self, state: str):
        if state not in STATE_CONFIG:
            return
        if state != self.state:
            self.state = state
            self.state_changed.emit(state)

    def _tick(self):
        cfg = STATE_CONFIG[self.state]
        self._t += 0.06 * cfg["pulse_speed"]
        self._rotation = (self._rotation + cfg["ring_speed"] * 2.2) % 360
        self.update()

    def _current_color(self) -> QColor:
        cfg = STATE_CONFIG[self.state]
        if cfg["color"] is not None:
            r, g, b = cfg["color"]
            return QColor(r, g, b)
        # "thinking" -> oscillate hue between cyan (~190) and magenta (~300)
        hue = 190 + (math.sin(self._t) + 1) / 2 * 110
        return QColor.fromHsv(int(hue), 220, 255)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        cfg = STATE_CONFIG[self.state]
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        base_radius = self._diameter / 2 * 0.62

        pulse = (math.sin(self._t) + 1) / 2  # 0..1
        radius = base_radius * (1 + cfg["pulse_amplitude"] * pulse)
        color = self._current_color()

        # --- Outer soft bloom ---
        bloom = QRadialGradient(cx, cy, radius * 2.3)
        bloom_color = QColor(color)
        bloom_color.setAlpha(90)
        bloom.setColorAt(0.0, bloom_color)
        edge_color = QColor(color)
        edge_color.setAlpha(0)
        bloom.setColorAt(1.0, edge_color)
        painter.setPen(Qt.NoPen)
        painter.setBrush(bloom)
        painter.drawEllipse(QRectF(cx - radius * 2.3, cy - radius * 2.3,
                                    radius * 4.6, radius * 4.6))

        # --- Rotating glow rings ---
        ring_pen_color = QColor(color)
        ring_pen_color.setAlpha(160)
        pen = QPen(ring_pen_color)
        pen.setWidthF(2.2)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        ring_radius = radius * 1.28
        for i, span in enumerate([70, 50, 90]):
            start_angle = (self._rotation + i * 120) * 16  # Qt uses 1/16th degrees
            painter.drawArc(QRectF(cx - ring_radius, cy - ring_radius,
                                    ring_radius * 2, ring_radius * 2),
                             int(start_angle), int(span * 16))

        # --- Expanding ripples (speaking state only) ---
        if cfg["ripples"]:
            for k in range(3):
                phase = (self._t * 0.6 + k / 3) % 1.0
                ripple_radius = radius * (1.2 + phase * 1.1)
                alpha = max(0, int(120 * (1 - phase)))
                ripple_color = QColor(color)
                ripple_color.setAlpha(alpha)
                rp = QPen(ripple_color)
                rp.setWidthF(1.6)
                painter.setPen(rp)
                painter.setBrush(Qt.NoBrush)
                painter.drawEllipse(QRectF(cx - ripple_radius, cy - ripple_radius,
                                            ripple_radius * 2, ripple_radius * 2))

        # --- Core sphere (bright offset highlight for a 3D feel) ---
        core = QRadialGradient(cx - radius * 0.35, cy - radius * 0.35, radius * 1.4)
        core.setColorAt(0.0, QColor(255, 255, 255, 235))
        mid_color = QColor(color)
        mid_color.setAlpha(230)
        core.setColorAt(0.35, mid_color)
        dark_color = QColor(color).darker(220)
        dark_color.setAlpha(255)
        core.setColorAt(1.0, dark_color)
        painter.setPen(Qt.NoPen)
        painter.setBrush(core)
        painter.drawEllipse(QRectF(cx - radius, cy - radius, radius * 2, radius * 2))

        painter.end()
