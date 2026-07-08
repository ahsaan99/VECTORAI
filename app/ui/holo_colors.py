"""
app/ui/holo_colors.py

Shared QColor palette for the holographic voice-assistant UI.
Kept separate from styles.py (QSS) because custom-painted widgets
(orb, waveform, background grid) need QColor objects, not CSS strings.
"""

from PySide6.QtGui import QColor

# Base
BG_DEEP = QColor(6, 9, 16)
GRID_LINE = QColor(58, 141, 255, 40)
VIGNETTE = QColor(0, 0, 0, 160)

# Neon accents
CYAN = QColor(64, 220, 255)
CYAN_SOFT = QColor(64, 220, 255, 90)
BLUE = QColor(58, 109, 240)
PURPLE = QColor(168, 92, 255)
GREEN = QColor(84, 240, 180)
WHITE_GLOW = QColor(230, 250, 255)

# Per-state orb color
STATE_COLORS = {
    "idle": CYAN,
    "listening": GREEN,
    "speaking": PURPLE,
}
