"""
app/ui/main_window.py

Main application window for Vector AI Assistant - holographic edition.
Layers a painted HoloBackground (grid floor + glow horizon) behind the
TopBar, Sidebar, ChatArea (center, swappable), RightPanel, and StatusBar,
all of which use translucent "glass" panels so the grid shows through.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QLabel, QStackedLayout
)

from app.ui.top_bar import TopBar
from app.ui.sidebar import Sidebar
from app.ui.chat_area import ChatArea
from app.ui.right_panel import RightPanel
from app.ui.holo_background import HoloBackground
from app.ui.effects import add_glow
from app.ui.styles import STYLESHEET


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

        # --- Central widget stacks two layers: the painted holo floor
        #     behind everything, and the real UI content on top. ---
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

        # Content must render above the background in the stack.
        stack_layout.setCurrentWidget(content)

        # --- Top bar ---
        self.top_bar = TopBar(user_name="Boss")
        content_layout.addWidget(self.top_bar)

        # --- Body: sidebar | center pages | right panel ---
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

        # --- Status bar ---
        self._build_status_bar()

        # --- Wiring ---
        self.sidebar.page_changed.connect(self._on_nav_changed)

    def _build_pages(self):
        self._page_index = {}

        self.chat_area = ChatArea()
        self._add_page("chat", self.chat_area)
        self._add_page("home", PlaceholderPage("Home"))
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

        # A soft pulse on the "AI Online" indicator - the one status
        # that should feel alive.
        add_glow(self._status_ai, color="#00e5ff", blur=14)
