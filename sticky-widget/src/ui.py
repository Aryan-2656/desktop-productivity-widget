"""
ui.py – Main window and task item widgets for Sticky Tasks.

Contains:
  - COLOR TOKENS (single source of truth for all hex values — never inline)
  - STYLESHEET   (one big Qt stylesheet built from those tokens)
  - TaskItem     (a single row: checkbox + label + delete button)
  - StickyWindow (the frameless draggable card, hosts task list + input)
"""

from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

import storage


# ══════════════════════════════════════════════════════════════════════════════
# COLOR TOKENS
# Define once here, reference throughout. Never hardcode hex values inline.
# ══════════════════════════════════════════════════════════════════════════════
C_BG           = "#1e1e2e"   # window / card background
C_SURFACE      = "#313244"   # input fields, hover states
C_BORDER       = "#45475a"   # input borders, dividers
C_ACCENT       = "#cba6f7"   # primary buttons, focus ring
C_ACCENT_HOVER = "#b794f4"   # accent hover state
C_TEXT_PRIMARY = "#cdd6f4"   # body text, titles
C_TEXT_MUTED   = "#6c7086"   # completed tasks, secondary labels
C_SUCCESS      = "#a6e3a1"   # checked / complete state
C_DANGER       = "#f38ba8"   # delete / close hover state


# ══════════════════════════════════════════════════════════════════════════════
# STYLESHEET
# Built from the token constants above so every color is traceable.
# ══════════════════════════════════════════════════════════════════════════════
STYLESHEET = f"""
/* ── Outer card ─────────────────────────────────────────── */
StickyWindow {{
    background-color: {C_BG};
    border-radius: 14px;
}}

/* ── Title bar ───────────────────────────────────────────── */
#titleBar {{
    background-color: {C_BG};
    border-top-left-radius: 14px;
    border-top-right-radius: 14px;
}}

#titleLabel {{
    color: {C_TEXT_PRIMARY};
    font-size: 13px;
    font-weight: 600;
    font-family: "Segoe UI";
}}

/* ── Title bar buttons (minimize / close) ────────────────── */
#titleBtn {{
    color: {C_TEXT_MUTED};
    background: transparent;
    border: none;
    font-size: 14px;
    font-family: "Segoe UI";
    padding: 4px 8px;
    border-radius: 6px;
}}
#titleBtn:hover {{
    background-color: {C_SURFACE};
    color: {C_TEXT_PRIMARY};
}}
#closeBtn {{
    color: {C_TEXT_MUTED};
    background: transparent;
    border: none;
    font-size: 14px;
    font-family: "Segoe UI";
    padding: 4px 8px;
    border-radius: 6px;
}}
#closeBtn:hover {{
    background-color: {C_DANGER};
    color: {C_BG};
}}

/* ── Scroll area & its contents ──────────────────────────── */
QScrollArea {{
    background: transparent;
    border: none;
}}
QScrollArea > QWidget > QWidget {{
    background: transparent;
}}
QScrollBar:vertical {{
    background: {C_BG};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {C_BORDER};
    border-radius: 3px;
    min-height: 24px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

/* ── Task row ────────────────────────────────────────────── */
#taskRow {{
    background: transparent;
}}

/* Checkbox — Qt uses the indicator sub-control for styling */
QCheckBox {{
    color: {C_TEXT_PRIMARY};
    font-size: 13px;
    font-family: "Segoe UI";
    spacing: 8px;
    background: transparent;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 2px solid {C_BORDER};
    background: transparent;
}}
QCheckBox::indicator:hover {{
    border-color: {C_ACCENT};
}}
QCheckBox::indicator:checked {{
    background-color: {C_SUCCESS};
    border-color: {C_SUCCESS};
    /* A ✓ mark drawn via image would go here; we use color as the cue instead */
}}

/* ── Task label (done state applied via setStyleSheet in code) */
#taskLabel {{
    color: {C_TEXT_PRIMARY};
    font-size: 13px;
    font-family: "Segoe UI";
    background: transparent;
}}

/* ── Delete button per row ───────────────────────────────── */
#deleteBtn {{
    color: transparent;
    background: transparent;
    border: none;
    font-size: 14px;
    font-family: "Segoe UI";
    padding: 0px 4px;
    border-radius: 4px;
}}
#taskRow:hover #deleteBtn {{
    color: {C_TEXT_MUTED};
}}
#deleteBtn:hover {{
    background-color: {C_DANGER};
    color: {C_BG};
}}

/* ── Divider line between task list and input area ───────── */
#divider {{
    background-color: {C_BORDER};
    max-height: 1px;
    min-height: 1px;
}}

/* ── Add-task input ──────────────────────────────────────── */
#taskInput {{
    background-color: {C_SURFACE};
    color: {C_TEXT_PRIMARY};
    border: 2px solid {C_BORDER};
    border-radius: 10px;
    font-size: 13px;
    font-family: "Segoe UI";
    padding: 8px 12px;
}}
#taskInput:focus {{
    border-color: {C_ACCENT};
    outline: none;
}}

/* ── Add button ──────────────────────────────────────────── */
#addBtn {{
    background-color: {C_ACCENT};
    color: {C_BG};
    border: none;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 600;
    font-family: "Segoe UI";
    padding: 8px 16px;
}}
#addBtn:hover {{
    background-color: {C_ACCENT_HOVER};
}}
#addBtn:pressed {{
    background-color: {C_ACCENT_HOVER};
}}
"""


# ══════════════════════════════════════════════════════════════════════════════
# TaskItem  — one row in the task list
# ══════════════════════════════════════════════════════════════════════════════
class TaskItem(QWidget):
    """
    A single task row containing:
      [checkbox]  [label text]  [× delete button]

    Signals are wired to callbacks provided by StickyWindow so
    this widget stays simple and doesn't need to know about persistence.

    Args:
        task_data  (dict): {"text": "...", "done": bool}
        on_toggle  (callable): called with no args when checkbox is clicked
        on_delete  (callable): called with no args when delete is clicked
    """

    def __init__(self, task_data: dict, on_toggle, on_delete, parent=None):
        super().__init__(parent)
        self.setObjectName("taskRow")
        self._task = task_data

        # ── Layout ────────────────────────────────────────────────────────
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 8, 4)   # 12px left, 8px right
        layout.setSpacing(8)

        # Checkbox — signals done/not-done state
        self._checkbox = QCheckBox()
        self._checkbox.setChecked(task_data["done"])
        self._checkbox.stateChanged.connect(self._handle_toggle)
        layout.addWidget(self._checkbox)

        # Label — shows task text; strikethrough + muted when done
        self._label = QLabel(task_data["text"])
        self._label.setObjectName("taskLabel")
        self._label.setWordWrap(True)
        self._label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout.addWidget(self._label)

        # Delete button — only visible when hovering (done via stylesheet)
        self._delete_btn = QPushButton("✕")
        self._delete_btn.setObjectName("deleteBtn")
        self._delete_btn.setFixedSize(24, 24)
        self._delete_btn.setCursor(Qt.PointingHandCursor)
        self._delete_btn.clicked.connect(on_delete)
        layout.addWidget(self._delete_btn)

        # Apply initial visual state
        self._apply_done_style(task_data["done"])

        # Store callback
        self._on_toggle = on_toggle

    # ── Private ───────────────────────────────────────────────────────────

    def _handle_toggle(self, state):
        """Update visual style then call the parent's on_toggle callback."""
        is_done = bool(state)
        self._task["done"] = is_done
        self._apply_done_style(is_done)
        self._on_toggle()

    def _apply_done_style(self, done: bool):
        """
        Toggle strikethrough text decoration and muted color on the label.
        We set style directly on the label because Qt stylesheets don't
        support conditional sub-control states easily.
        """
        if done:
            self._label.setStyleSheet(
                f"color: {C_TEXT_MUTED}; text-decoration: line-through;"
                f"font-size: 13px; font-family: 'Segoe UI';"
            )
        else:
            self._label.setStyleSheet(
                f"color: {C_TEXT_PRIMARY}; text-decoration: none;"
                f"font-size: 13px; font-family: 'Segoe UI';"
            )


# ══════════════════════════════════════════════════════════════════════════════
# StickyWindow  — the main floating card
# ══════════════════════════════════════════════════════════════════════════════
class StickyWindow(QWidget):
    """
    The main application window.

    Layout (top to bottom):
      ┌─────────────────────────────┐
      │  [title bar]  Tasks  _ ×   │  ← draggable
      ├─────────────────────────────┤
      │  [scrollable task list]     │
      ├─────────────────────────────┤
      │  [input field]  [+ Add]    │
      └─────────────────────────────┘

    Frameless + drop shadow via Qt.FramelessWindowHint + platform hack.
    No WindowStaysOnTopHint — the user wants it to behave like a normal widget.
    """

    def __init__(self):
        super().__init__()

        # ── Window flags ──────────────────────────────────────────────────
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
        # Qt.Tool keeps it out of the taskbar; frameless removes OS chrome.
        # We deliberately omit Qt.WindowStaysOnTopHint per user preference.

        self.setAttribute(Qt.WA_TranslucentBackground)  # needed for rounded corners + shadow

        self.setMinimumSize(280, 360)
        self.resize(300, 420)

        # ── Task data (loaded from disk) ──────────────────────────────────
        self._tasks = storage.load_tasks()

        # ── Drag state ────────────────────────────────────────────────────
        self._drag_pos = QPoint()

        # ── Build UI ──────────────────────────────────────────────────────
        self._build_ui()
        self._refresh_task_list()

        # Apply the global stylesheet
        self.setStyleSheet(STYLESHEET)

    # ── UI construction ───────────────────────────────────────────────────

    def _build_ui(self):
        """Construct all widgets and layouts."""

        # Outer layout — for the drop shadow margin
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)   # space for shadow
        outer.setSpacing(0)

        # Card widget (what looks like the sticky note)
        self._card = QWidget()
        self._card.setObjectName("StickyWindow")
        self._card.setStyleSheet(f"""
            QWidget#StickyWindow {{
                background-color: {C_BG};
                border-radius: 14px;
            }}
        """)
        outer.addWidget(self._card)

        card_layout = QVBoxLayout(self._card)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(0)

        # 1. Title bar
        card_layout.addWidget(self._build_title_bar())

        # 2. Scrollable task list
        self._task_container = QWidget()
        self._task_container.setObjectName("taskContainer")
        self._task_layout = QVBoxLayout(self._task_container)
        self._task_layout.setContentsMargins(0, 8, 0, 8)
        self._task_layout.setSpacing(0)
        self._task_layout.addStretch()  # pushes tasks to top

        scroll = QScrollArea()
        scroll.setWidget(self._task_container)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        card_layout.addWidget(scroll, stretch=1)

        # 3. Divider line
        divider = QFrame()
        divider.setObjectName("divider")
        card_layout.addWidget(divider)

        # 4. Input area
        card_layout.addLayout(self._build_input_area())

    def _build_title_bar(self) -> QWidget:
        """Create the draggable title bar with label + minimize + close."""
        bar = QWidget()
        bar.setObjectName("titleBar")
        bar.setFixedHeight(44)   # 44px — from spacing scale (16+12+16)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 8, 0)
        layout.setSpacing(4)

        # "Sticky Tasks" label
        title = QLabel("Sticky Tasks")
        title.setObjectName("titleLabel")
        layout.addWidget(title)

        layout.addStretch()

        # Minimize button — collapses to tray (same behavior as close)
        minimize_btn = QPushButton("−")
        minimize_btn.setObjectName("titleBtn")
        minimize_btn.setFixedSize(28, 28)
        minimize_btn.setToolTip("Minimize")
        minimize_btn.setCursor(Qt.PointingHandCursor)
        minimize_btn.clicked.connect(self.hide)
        layout.addWidget(minimize_btn)

        # Close button — hides to tray (does NOT quit the app)
        close_btn = QPushButton("✕")
        close_btn.setObjectName("closeBtn")
        close_btn.setFixedSize(28, 28)
        close_btn.setToolTip("Hide to tray")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.hide)
        layout.addWidget(close_btn)

        return bar

    def _build_input_area(self) -> QHBoxLayout:
        """Create the add-task input field and button."""
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 12, 12, 16)
        layout.setSpacing(8)

        self._input = QLineEdit()
        self._input.setObjectName("taskInput")
        self._input.setPlaceholderText("Add a task…")   # brand voice: human, not corporate
        self._input.returnPressed.connect(self._add_task)
        layout.addWidget(self._input)

        add_btn = QPushButton("+ Add")
        add_btn.setObjectName("addBtn")
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.clicked.connect(self._add_task)
        layout.addWidget(add_btn)

        return layout

    # ── Task list management ──────────────────────────────────────────────

    def _refresh_task_list(self):
        """
        Clear and rebuild the task list UI from self._tasks.

        Called at startup and whenever the task data changes. This simple
        approach (full rebuild) is easy to understand and fast enough for
        a personal to-do list.
        """
        # Remove all existing task rows (but keep the stretch at the end)
        while self._task_layout.count() > 1:
            item = self._task_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add a TaskItem widget for each task
        for index, task in enumerate(self._tasks):
            # Capture index in the closure with a default argument
            def make_toggle(i):
                def on_toggle():
                    storage.save_tasks(self._tasks)
                return on_toggle

            def make_delete(i):
                def on_delete():
                    del self._tasks[i]
                    storage.save_tasks(self._tasks)
                    self._refresh_task_list()
                return on_delete

            row = TaskItem(task, make_toggle(index), make_delete(index))
            self._task_layout.insertWidget(self._task_layout.count() - 1, row)

    def _add_task(self):
        """Read the input field, create a new task, save, and refresh."""
        text = self._input.text().strip()
        if not text:
            return   # ignore empty submissions

        self._tasks.append({"text": text, "done": False})
        storage.save_tasks(self._tasks)
        self._input.clear()
        self._refresh_task_list()

    # ── Drag-to-move (custom title bar) ───────────────────────────────────

    def mousePressEvent(self, event):
        """Record the start position when the user clicks on the title bar."""
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        """Move the window as the user drags."""
        if event.buttons() == Qt.LeftButton and not self._drag_pos.isNull():
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        """Reset drag state on release."""
        self._drag_pos = QPoint()

    # ── Window close intercept ────────────────────────────────────────────

    def closeEvent(self, event):
        """
        Intercept the close event so the window hides to the tray
        instead of quitting the application.
        """
        event.ignore()
        self.hide()
        # The tray icon notifies the user it's still running
        if hasattr(self, "_tray"):
            self._tray.showMessage(
                "Sticky Tasks",
                "Still running in the system tray.",
                QSystemTrayIcon.MessageIcon.Information,
                2000,
            )

    def set_tray(self, tray):
        """
        Give the window a reference to the tray so it can update
        the Show/Hide label when hiding itself.
        """
        self._tray = tray
