"""
tray.py – System tray icon for Sticky Tasks.

Responsibilities:
  - Create a QSystemTrayIcon using the shared app icon (see icon.py).
  - Provide a context menu with: Show/Hide, Quit.
  - Emit signals so main.py can wire up show/hide/quit actions.
"""

from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from icon import make_icon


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
        super().__init__(make_icon(), parent)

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
            self._window.raise_()         # ensure it's on top
            self._window.activateWindow() # give it keyboard focus
            self._toggle_action.setText("Hide")

    def _on_activated(self, reason):
        """Single-click OR double-click on the tray icon toggles visibility.

        On Windows, single-click (Trigger) is the conventional behaviour
        for tray notification icons.  Double-click (DoubleClick) is kept
        as a fallback for power users.
        """
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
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
