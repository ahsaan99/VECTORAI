"""
app/ui/main_window.py

Main application window for Vector AI Assistant.
Assembles: TopBar, Sidebar, ChatArea (center, swappable), RightPanel, StatusBar.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget, QLabel
)

from app.ui.top_bar import TopBar
from app.ui.sidebar import Sidebar
from app.ui.chat_area import ChatArea
from app.ui.voice_page import VoicePage
from app.ui.right_panel import RightPanel
from app.ui.styles import STYLESHEET


class PlaceholderPage(QWidget):
    """Simple placeholder for pages that don't have real content yet."""

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel(f"{title}\n\n(coming soon)")
        label.setObjectName("PlaceholderLabel")
        layout.addWidget(label, alignment=Qt.AlignCenter)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vector AI Assistant")
        self.resize(1200, 750)
        self.setMinimumSize(960, 600)
        self.setStyleSheet(STYLESHEET)

        central = QWidget()
        central.setObjectName("Central")
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # --- Top bar ---
        self.top_bar = TopBar(user_name="Boss")
        root_layout.addWidget(self.top_bar)

        # --- Body: sidebar | center pages | right panel ---
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self.sidebar = Sidebar()
        body_layout.addWidget(self.sidebar)

        self.pages = QStackedWidget()
        self.pages.setObjectName("PageStack")
        self._build_pages()
        body_layout.addWidget(self.pages, stretch=1)

        self.right_panel = RightPanel()
        body_layout.addWidget(self.right_panel)

        root_layout.addWidget(body, stretch=1)

        # --- Status bar ---
        self._build_status_bar()

        # --- Wiring ---
        self.sidebar.page_changed.connect(self._on_nav_changed)

    def _build_pages(self):
        self._page_index = {}

        # The holographic voice assistant is the primary experience —
        # used for both "Home" and "Voice" in the sidebar.
        self.voice_page = VoicePage()
        self._add_page("home", self.voice_page)
        self._add_page("voice", self.voice_page)

        # Plain text chat kept as a secondary, opt-in view.
        self.chat_area = ChatArea()
        self._add_page("chat", self.chat_area)

        self._add_page("vision", PlaceholderPage("Vision"))
        self._add_page("gesture", PlaceholderPage("Gesture"))
        self._add_page("memory", PlaceholderPage("Memory"))
        self._add_page("tasks", PlaceholderPage("Tasks"))
        self._add_page("coding", PlaceholderPage("Coding"))
        self._add_page("settings", PlaceholderPage("Settings"))

        self.pages.setCurrentWidget(self.voice_page)

    def _add_page(self, key: str, widget: QWidget):
        self._page_index[key] = widget
        self.pages.addWidget(widget)

    def _on_nav_changed(self, key: str):
        widget = self._page_index.get(key)
        if widget is not None:
            self.pages.setCurrentWidget(widget)

    def _build_status_bar(self):
        status = self.statusBar()
        status.setObjectName("StatusBar")
        status.showMessage("Ready")

        self._status_mic = QLabel("🎤 Ready")
        self._status_camera = QLabel("📷 Camera")
        self._status_ai = QLabel("🤖 Online")
        self._status_net = QLabel("🌐 Connected")

        for lbl in (self._status_mic, self._status_camera,
                    self._status_ai, self._status_net):
            lbl.setObjectName("StatusItem")
            status.addPermanentWidget(lbl)
