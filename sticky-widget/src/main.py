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
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from ui import StickyWindow
from tray import TrayIcon


def _app_icon_path() -> Path:
    """
    Resolve assets/icon.ico both when running from source (`python
    src/main.py`) and from a PyInstaller --onefile build, where bundled
    data is unpacked to a temp dir referenced by sys._MEIPASS.
    """
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / "assets" / "icon.ico"


def main():
    # QApplication must be created before any widgets.
    # sys.argv is passed in so Qt can process any command-line flags it knows about.
    app = QApplication(sys.argv)

    # Prevent the app from quitting when the last *visible* window is closed —
    # we hide to the tray instead of quitting.
    app.setQuitOnLastWindowClosed(False)

    # App-wide icon: shows in the taskbar, Alt+Tab, and window title bar.
    app_icon = QIcon(str(_app_icon_path()))
    app.setWindowIcon(app_icon)

    # Create the main window
    window = StickyWindow()
    window.setWindowIcon(app_icon)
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
