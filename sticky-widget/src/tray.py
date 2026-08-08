"""
tray.py – System tray icon for Sticky Tasks.

Responsibilities:
  - Create a QSystemTrayIcon with a programmatically-drawn icon.
  - Provide a context menu with: Show/Hide, Quit.
  - Emit signals so main.py can wire up show/hide/quit actions.

The icon is drawn with Qt's QPainter — a rounded square in the `bg` color
with the letter "S" in the `accent` color. No external image files needed.
"""

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon


# ── Color tokens (imported from ui.py values — duplicated here to avoid
#    circular imports; ui.py is the single source of truth for the UI layer)
_BG = "#1e1e2e"
_ACCENT = "#cba6f7"


def _make_tray_icon() -> QIcon:
    """
    Draw a 64×64 tray icon in code:
      - Rounded square filled with `bg` color.
      - Letter "S" centered in `accent` color.

    Returns a QIcon ready to hand to QSystemTrayIcon.
    """
    size = 64
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)  # start with a transparent canvas

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    # Draw the rounded-square background
    painter.setBrush(QColor(_BG))
    painter.setPen(Qt.NoPen)
    painter.drawRoundedRect(QRect(2, 2, size - 4, size - 4), 14, 14)

    # Draw the "S" glyph in accent color
    painter.setPen(QColor(_ACCENT))
    font = QFont("Segoe UI", 32, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(QRect(0, 0, size, size), Qt.AlignCenter, "S")

    painter.end()
    return QIcon(pixmap)


class TrayIcon(QSystemTrayIcon):
    """
    Wraps QSystemTrayIcon with a context menu and helpers.

    Usage:
        tray = TrayIcon(window)
        tray.show()

    The tray receives a reference to the main window so it can call
    show()/hide() on it directly from the menu actions.
    """

    def __init__(self, window, parent=None):
        super().__init__(_make_tray_icon(), parent)

        self._window = window

        # Tray tooltip shown on hover
        self.setToolTip("Sticky Tasks")

        # Build the right-click context menu
        menu = QMenu()

        self._toggle_action = menu.addAction("Hide")
        self._toggle_action.triggered.connect(self._toggle_window)

        menu.addSeparator()

        quit_action = menu.addAction("Quit")
        quit_action.triggered.connect(self._quit_app)

        self.setContextMenu(menu)

        # Double-clicking the tray icon also toggles the window
        self.activated.connect(self._on_activated)

    # ── Slots ──────────────────────────────────────────────────────────────

    def _toggle_window(self):
        """Show the window if hidden, hide it if visible."""
        if self._window.isVisible():
            self._window.hide()
            self._toggle_action.setText("Show")
        else:
            self._window.show()
            self._window.raise_()     # bring it to the front
            self._window.activateWindow()
            self._toggle_action.setText("Hide")

    def _on_activated(self, reason):
        """Double-click on tray icon toggles visibility."""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._toggle_window()

    def _quit_app(self):
        """Quit the application entirely."""
        from PySide6.QtWidgets import QApplication
        QApplication.quit()

    # ── Public helpers ─────────────────────────────────────────────────────

    def update_toggle_label(self, window_visible: bool):
        """
        Sync the Show/Hide label with the actual window state.
        Call this whenever the window is shown or hidden externally
        (e.g. from the title bar's close button).
        """
        self._toggle_action.setText("Hide" if window_visible else "Show")
