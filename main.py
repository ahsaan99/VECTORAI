"""
main.py

Entry point for Vector AI Assistant.
Kept intentionally thin — all real UI logic lives in app/ui/.
"""

import sys

from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Vector AI Assistant")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
