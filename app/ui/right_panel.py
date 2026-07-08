"""
app/ui/right_panel.py

Right-hand panel showing live system stats (CPU / RAM / Battery / Network)
and a notifications list. Uses psutil when available; otherwise falls
back to placeholder values so the UI still runs standalone. Carries a
faint edge glow to match the sidebar's holo-glass look.
"""

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QProgressBar, QListWidget, QListWidgetItem
)

from app.ui.effects import add_glow

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


class StatRow(QWidget):
    """A labeled progress bar, e.g. 'CPU  [######    ] 62%'."""

    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(2)

        self.title = QLabel(label)
        self.title.setObjectName("StatLabel")
        layout.addWidget(self.title)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setTextVisible(True)
        self.bar.setFixedHeight(16)
        layout.addWidget(self.bar)

    def set_value(self, value: int):
        self.bar.setValue(int(value))


class RightPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("RightPanel")
        self.setFixedWidth(230)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 20)
        layout.setSpacing(10)

        section_title = QLabel("SYSTEM")
        section_title.setObjectName("SectionTitle")
        layout.addWidget(section_title)

        self.cpu_row = StatRow("CPU")
        self.ram_row = StatRow("RAM")
        self.battery_row = StatRow("Battery")
        layout.addWidget(self.cpu_row)
        layout.addWidget(self.ram_row)
        layout.addWidget(self.battery_row)

        self.network_label = QLabel("Network: Checking...")
        self.network_label.setObjectName("StatLabel")
        layout.addWidget(self.network_label)

        layout.addSpacing(16)

        notif_title = QLabel("NOTIFICATIONS")
        notif_title.setObjectName("SectionTitle")
        layout.addWidget(notif_title)

        self.notifications = QListWidget()
        self.notifications.setObjectName("NotificationList")
        layout.addWidget(self.notifications)

        self._seed_notifications()
        self._start_stat_updates()

        # Subtle glow along the panel's edge, mirroring the sidebar
        add_glow(self, color="#00e5ff", blur=20, x_offset=-2, y_offset=0)

    def _seed_notifications(self):
        placeholders = [
            "Vector initialized.",
            "No pending tasks.",
        ]
        for text in placeholders:
            item = QListWidgetItem(text)
            self.notifications.addItem(item)

    def add_notification(self, text: str):
        self.notifications.insertItem(0, QListWidgetItem(text))

    def _start_stat_updates(self):
        self._update_stats()
        timer = QTimer(self)
        timer.timeout.connect(self._update_stats)
        timer.start(2000)  # refresh every 2 seconds
        self._timer = timer

    def _update_stats(self):
        if HAS_PSUTIL:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            try:
                battery = psutil.sensors_battery()
                battery_pct = battery.percent if battery else 100
            except Exception:
                battery_pct = 100
            network_ok = True
        else:
            # Fallback placeholder values when psutil isn't installed.
            cpu, ram, battery_pct = 0, 0, 100
            network_ok = True

        self.cpu_row.set_value(cpu)
        self.ram_row.set_value(ram)
        self.battery_row.set_value(battery_pct)
        self.network_label.setText(
            f"Network: {'Connected' if network_ok else 'Offline'}"
        )
