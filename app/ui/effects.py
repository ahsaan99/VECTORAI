"""
app/ui/effects.py

Small helpers for the holographic look: a neon drop-shadow "glow"
attached to any widget, optionally pulsing (blur radius breathing
in and out) so the UI feels alive rather than static.
"""

from PySide6.QtCore import QPropertyAnimation, QEasingCurve, QSequentialAnimationGroup
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QWidget


def add_glow(widget: QWidget, color: str = "#00e5ff", blur: int = 24,
             x_offset: int = 0, y_offset: int = 0) -> QGraphicsDropShadowEffect:
    """Attach a neon glow to a widget and return the effect (for further tweaking)."""
    effect = QGraphicsDropShadowEffect(widget)
    effect.setColor(QColor(color))
    effect.setBlurRadius(blur)
    effect.setOffset(x_offset, y_offset)
    widget.setGraphicsEffect(effect)
    return effect


def add_pulsing_glow(widget: QWidget, color: str = "#00e5ff",
                      min_blur: int = 10, max_blur: int = 35,
                      duration_ms: int = 1400) -> QSequentialAnimationGroup:
    """
    Attach a glow that breathes between min_blur and max_blur forever.
    Keeps references on the widget itself so they aren't garbage collected.
    """
    effect = add_glow(widget, color=color, blur=min_blur)

    grow = QPropertyAnimation(effect, b"blurRadius", widget)
    grow.setStartValue(min_blur)
    grow.setEndValue(max_blur)
    grow.setDuration(duration_ms)
    grow.setEasingCurve(QEasingCurve.InOutSine)

    shrink = QPropertyAnimation(effect, b"blurRadius", widget)
    shrink.setStartValue(max_blur)
    shrink.setEndValue(min_blur)
    shrink.setDuration(duration_ms)
    shrink.setEasingCurve(QEasingCurve.InOutSine)

    group = QSequentialAnimationGroup(widget)
    group.addAnimation(grow)
    group.addAnimation(shrink)
    group.setLoopCount(-1)  # forever
    group.start()

    widget._glow_effect = effect
    widget._glow_animation = group

    return group
