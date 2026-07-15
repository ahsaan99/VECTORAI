"""
app/ui/main_window.py

Main application window for Vector AI Assistant.
Layers a painted HoloBackground behind the TopBar, Sidebar, page
stack (Home = orb centerpiece, Chat, etc.), RightPanel, and
StatusBar. Also owns the AppManager (which discovers and loads
plugins from app/plugins/) and the Developer Console overlay
(F12 to toggle).
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QLabel, QStackedLayout
)

from app.ui.top_bar import TopBar
from app.ui.sidebar import Sidebar
from app.ui.home_page import HomePage
from app.ui.chat_area import ChatArea
from app.ui.right_panel import RightPanel
from app.ui.holo_background import HoloBackground
from app.ui.dev_console import DevConsole
from app.ui.effects import add_glow
from app.ui.styles import STYLESHEET

from app.core.app_manager import AppManager
from app.core.event_bus import event_bus
from app.core.events import MIC_STARTED, MIC_STOPPED, MIC_ERROR
from app.core.settings import settings


class PlaceholderPage(QWidget):
    """Simple placeholder for pages that don't have real content yet."""

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel(f"[ {title.upper()} ]\n\nMODULE NOT YET ONLINE")
        label.setObjectName("PlaceholderLabel")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label, alignment=Qt.AlignCenter)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vector AI Assistant")
        self.resize(1240, 780)
        self.setMinimumSize(980, 620)
        self.setStyleSheet(STYLESHEET)

        central = QWidget()
        central.setObjectName("Central")
        self.setCentralWidget(central)

        stack_layout = QStackedLayout(central)
        stack_layout.setStackingMode(QStackedLayout.StackAll)
        stack_layout.setContentsMargins(0, 0, 0, 0)

        self.background = HoloBackground()
        stack_layout.addWidget(self.background)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        stack_layout.addWidget(content)
        stack_layout.setCurrentWidget(content)

        self.top_bar = TopBar(user_name=settings.get("username", "Boss"))
        content_layout.addWidget(self.top_bar)

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(12, 12, 12, 12)
        body_layout.setSpacing(12)

        self.sidebar = Sidebar()
        body_layout.addWidget(self.sidebar)

        self.pages = QStackedWidget()
        self.pages.setObjectName("PageStack")
        self._build_pages()
        body_layout.addWidget(self.pages, stretch=1)

        self.right_panel = RightPanel()
        body_layout.addWidget(self.right_panel)

        content_layout.addWidget(body, stretch=1)

        self._build_status_bar()

        self.sidebar.page_changed.connect(self._on_nav_changed)

        # --- Developer console overlay (F12) ---
        self.dev_console = DevConsole(self)
        self._position_dev_console()

        # --- Plugin system: discovers and loads everything in app/plugins/ ---
        self.app_manager = AppManager()
        loaded = self.app_manager.load_plugins("app.plugins")
        self.statusBar().showMessage(
            f"SYSTEM READY — plugins loaded: {', '.join(loaded) if loaded else 'none'}"
        )

    def _build_pages(self):
        self._page_index = {}

        self._add_page("home", HomePage())
        self._add_page("chat", ChatArea())
        self._add_page("voice", PlaceholderPage("Voice"))
        self._add_page("vision", PlaceholderPage("Vision"))
        self._add_page("gesture", PlaceholderPage("Gesture"))
        self._add_page("memory", PlaceholderPage("Memory"))
        self._add_page("tasks", PlaceholderPage("Tasks"))
        self._add_page("coding", PlaceholderPage("Coding"))
        self._add_page("settings", PlaceholderPage("Settings"))

        self.pages.setCurrentWidget(self._page_index["home"])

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
        status.showMessage("SYSTEM READY")

        self._status_mic = QLabel("🎤 MIC READY")
        self._status_camera = QLabel("📷 CAMERA OFF")
        self._status_ai = QLabel("🤖 AI ONLINE")
        self._status_net = QLabel("🌐 CONNECTED")

        for lbl in (self._status_mic, self._status_camera,
                    self._status_ai, self._status_net):
            lbl.setObjectName("StatusItem")
            status.addPermanentWidget(lbl)

        add_glow(self._status_ai, color="#00e5ff", blur=14)

        event_bus.subscribe(MIC_STARTED, lambda: self._status_mic.setText("🎤 LISTENING"))
        event_bus.subscribe(MIC_STOPPED, lambda: self._status_mic.setText("🎤 MIC READY"))
        event_bus.subscribe(MIC_ERROR, lambda _msg: self._status_mic.setText("🎤 MIC ERROR"))

    # --- Developer console overlay geometry ---
    def _position_dev_console(self):
        console_height = 260
        self.dev_console.setGeometry(0, self.height() - console_height, self.width(), console_height)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._position_dev_console()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_F12 and settings.get("developer_mode", True):
            self.dev_console.toggle()
        else:
            super().keyPressEvent(event)
