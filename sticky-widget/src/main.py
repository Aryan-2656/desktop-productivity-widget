"""
main.py – Entry point for Sticky Tasks.

This file:
  1. Creates the QApplication (the heart of any Qt program).
  2. Creates the StickyWindow (our floating card) and shows it.
  3. Creates the TrayIcon and links it to the window.
  4. Hands control to Qt's event loop (app.exec()).

Run with:
    python src/main.py
"""

import sys

from PySide6.QtWidgets import QApplication

from ui import StickyWindow
from tray import TrayIcon


def main():
    # QApplication must be created before any widgets.
    # sys.argv is passed in so Qt can process any command-line flags it knows about.
    app = QApplication(sys.argv)

    # Prevent the app from quitting when the last *visible* window is closed —
    # we hide to the tray instead of quitting.
    app.setQuitOnLastWindowClosed(False)

    # Create the main window
    window = StickyWindow()
    window.show()

    # Create the system tray icon and link it to the window
    tray = TrayIcon(window)
    tray.show()

    # Give the window a reference to the tray so it can sync the Show/Hide label
    window.set_tray(tray)

    # Start the Qt event loop — this blocks until the app quits
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
