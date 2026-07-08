"""
app/ui/sidebar.py

Left navigation sidebar for Vector AI Assistant.
Each entry is a checkable button; clicking one emits page_changed(name)
so the main window can swap the center content. The whole panel carries
a faint cyan edge-glow to read as a floating "glass" holo panel.
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QButtonGroup

from app.ui.effects import add_glow

NAV_ITEMS = [
    ("home", "🏠  Home"),
    ("chat", "💬  Chat"),
    ("voice", "🎤  Voice"),
    ("vision", "👁  Vision"),
    ("gesture", "🖐  Gesture"),
    ("memory", "🧠  Memory"),
    ("tasks", "📅  Tasks"),
    ("coding", "💻  Coding"),
    ("settings", "⚙  Settings"),
]


class Sidebar(QWidget):
    page_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(190)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 16, 10, 16)
        layout.setSpacing(6)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

        for key, label in NAV_ITEMS:
            btn = QPushButton(label)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _checked, k=key: self.page_changed.emit(k))
            self._group.addButton(btn)
            layout.addWidget(btn)

        layout.addStretch()

        # Default selection: Home
        first_button = self._group.buttons()[0]
        first_button.setChecked(True)

        # Subtle glow along the panel's edge so it reads as a holo pane
        add_glow(self, color="#00e5ff", blur=20, x_offset=2, y_offset=0)
