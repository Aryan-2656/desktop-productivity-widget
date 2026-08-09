"""
ui.py – Main window and task item widgets for Sticky Tasks.

Contains:
  - COLOR TOKENS (single source of truth for all hex values — never inline)
  - STYLESHEET   (one big Qt stylesheet built from those tokens)
  - TaskItem     (a single row: checkbox + label + delete button)
  - StickyWindow (the frameless draggable card, hosts task list + input)
"""

from PySide6.QtCore import (
    QAbstractAnimation,
    QEasingCurve,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QRectF,
    QSettings,
    QVariantAnimation,
    Qt,
)
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QAbstractButton,
    QApplication,
    QFrame,
    QGraphicsOpacityEffect,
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
# Palette matches VS Code's "Dark Modern" theme.
# ══════════════════════════════════════════════════════════════════════════════
C_BG           = "#1e1e1e"   # window / card background (editor background)
C_SURFACE      = "#2a2d2e"   # input fields, hover states (list hover background)
C_BORDER       = "#3c3c3c"   # input borders, dividers
C_ACCENT       = "#0078d4"   # primary buttons, focus ring, checkmark (button background)
C_ACCENT_HOVER = "#026ec1"   # accent hover state (button hover background)
C_TEXT_PRIMARY = "#cccccc"   # body text, titles (editor foreground)
C_TEXT_MUTED   = "#9d9d9d"   # completed tasks, secondary labels (description foreground)
C_ICON         = "#c5c5c5"   # row icon glyphs, e.g. the delete button (icon foreground)
C_DANGER       = "#f14c4c"   # delete / close hover state (error foreground)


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

/* Title bar buttons (minimize / close) and the per-row delete button are
   AnimatedButton instances (see below) — they build their own inline
   stylesheet in Python so their hover colors can fade smoothly, so they
   are intentionally not styled here. */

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

/* The task checkbox is a hand-painted AnimatedCheckBox (see below), not
   a QCheckBox, so its look lives in Python, not here. */

/* ── Task label (done state applied via setStyleSheet in code) */
#taskLabel {{
    color: {C_TEXT_PRIMARY};
    font-size: 13px;
    font-family: "Segoe UI";
    background: transparent;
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

/* Add button is an AnimatedButton (see below) — styled in Python. */
"""


# ══════════════════════════════════════════════════════════════════════════════
# AnimatedButton  — a QPushButton with a smooth (not instant) hover fade
# ══════════════════════════════════════════════════════════════════════════════
class AnimatedButton(QPushButton):
    """
    A flat QPushButton whose background/text color fade in on hover
    instead of snapping instantly.

    Qt stylesheets don't support CSS-style transitions, so this animates
    the fade in Python: a QVariantAnimation walks a 0→1 "hover progress"
    value and re-applies an inline stylesheet on every frame, interpolating
    between the "normal" and "hover" colors passed in.

    Per brandGuidelines.md: transitions stay short (150ms) and calm
    (Qt.OutCubic — no bouncy/elastic easing).
    """

    def __init__(
        self,
        text="",
        *,
        object_name="",
        normal_bg=C_BG,
        hover_bg=C_SURFACE,
        normal_fg=C_TEXT_MUTED,
        hover_fg=C_TEXT_PRIMARY,
        radius=6,
        font_size=14,
        font_weight="400",
        padding="4px 8px",
        parent=None,
    ):
        super().__init__(text, parent)
        if object_name:
            self.setObjectName(object_name)

        self._normal_bg = self._to_color(normal_bg)
        self._hover_bg = self._to_color(hover_bg)
        self._normal_fg = self._to_color(normal_fg)
        self._hover_fg = self._to_color(hover_fg)
        self._radius = radius
        self._font_size = font_size
        self._font_weight = font_weight
        self._padding = padding

        self.setCursor(Qt.PointingHandCursor)
        self.setFlat(True)  # our own stylesheet fully controls the look

        self._anim = QVariantAnimation(self)
        self._anim.setDuration(150)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._apply_progress)
        self._apply_progress(0.0)  # start in the normal (non-hover) state

    @staticmethod
    def _to_color(value) -> QColor:
        return QColor(0, 0, 0, 0) if value == "transparent" else QColor(value)

    def enterEvent(self, event):
        self._animate_to(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animate_to(0.0)
        super().leaveEvent(event)

    def _animate_to(self, target: float):
        """Animate from wherever the fade currently is toward `target`."""
        current = self._anim.currentValue()
        self._anim.stop()
        self._anim.setStartValue(current if current is not None else 0.0)
        self._anim.setEndValue(target)
        self._anim.start()

    def _apply_progress(self, t: float):
        """Interpolate colors at hover-progress `t` (0=normal, 1=hover)."""
        bg = self._lerp(self._normal_bg, self._hover_bg, t)
        fg = self._lerp(self._normal_fg, self._hover_fg, t)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba({bg.red()}, {bg.green()}, {bg.blue()}, {bg.alpha()});
                color: {fg.name()};
                border: none;
                border-radius: {self._radius}px;
                font-size: {self._font_size}px;
                font-weight: {self._font_weight};
                font-family: "Segoe UI";
                padding: {self._padding};
            }}
        """)

    @staticmethod
    def _lerp(c1: QColor, c2: QColor, t: float) -> QColor:
        """Linearly interpolate between two colors at position t in [0, 1]."""
        return QColor(
            round(c1.red() + (c2.red() - c1.red()) * t),
            round(c1.green() + (c2.green() - c1.green()) * t),
            round(c1.blue() + (c2.blue() - c1.blue()) * t),
            round(c1.alpha() + (c2.alpha() - c1.alpha()) * t),
        )


# ══════════════════════════════════════════════════════════════════════════════
# AnimatedCheckBox  — a hand-painted checkbox with a smoothly-appearing tick
# ══════════════════════════════════════════════════════════════════════════════
class AnimatedCheckBox(QAbstractButton):
    """
    A small checkable square, styled like VS Code's checkboxes: an outlined
    box that never fills solid — checking it just draws an accent-colored
    tick that fades and scales smoothly into place, instead of the box
    turning a solid color.

    Qt's built-in QCheckBox only supports instant state changes via
    stylesheets, so this paints itself in Python to animate the tick.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(18, 18)
        self._hovered = False

        self._tick_progress = 0.0  # 0 = no tick, 1 = fully drawn tick
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._set_tick_progress)

        self.toggled.connect(self._animate_tick)

    def _animate_tick(self, checked: bool):
        self._anim.stop()
        self._anim.setStartValue(self._tick_progress)
        self._anim.setEndValue(1.0 if checked else 0.0)
        self._anim.start()

    def _set_tick_progress(self, value: float):
        self._tick_progress = value
        self.update()  # trigger a repaint with the new tick progress

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        box = QRectF(1, 1, self.width() - 2, self.height() - 2)

        # Border: accent while checked or hovered, muted otherwise. The box
        # itself is never filled — only the tick inside it gets colored.
        border_color = C_ACCENT if (self.isChecked() or self._hovered) else C_BORDER
        painter.setPen(QPen(QColor(border_color), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(box, 4, 4)

        if self._tick_progress > 0:
            painter.save()
            # Scale the tick in from the box's center for a gentle "pop"
            # instead of just snapping to full size.
            scale = 0.5 + 0.5 * self._tick_progress
            painter.translate(box.center())
            painter.scale(scale, scale)
            painter.translate(-box.center())
            painter.setOpacity(self._tick_progress)

            pen = QPen(QColor(C_ACCENT))
            pen.setWidthF(2.2)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)

            tick = QPainterPath()
            tick.moveTo(box.left() + box.width() * 0.22, box.top() + box.height() * 0.52)
            tick.lineTo(box.left() + box.width() * 0.42, box.top() + box.height() * 0.74)
            tick.lineTo(box.left() + box.width() * 0.80, box.top() + box.height() * 0.28)
            painter.drawPath(tick)
            painter.restore()

        painter.end()


# ══════════════════════════════════════════════════════════════════════════════
# TaskItem  — one row in the task list
# ══════════════════════════════════════════════════════════════════════════════
class TaskItem(QWidget):
    """
    A single task row containing:
      [checkbox]  [label text]  [× delete button]

    The delete button (self.delete_btn) is always visible — StickyWindow
    connects its `clicked` signal directly since deleting also needs to
    animate the whole row away, which is StickyWindow's job (it owns the
    layout).

    Args:
        task_data  (dict): {"text": "...", "done": bool}
        on_toggle  (callable): called with no args when checkbox is clicked
    """

    def __init__(self, task_data: dict, on_toggle, parent=None):
        super().__init__(parent)
        self.setObjectName("taskRow")
        self._task = task_data

        # ── Layout ────────────────────────────────────────────────────────
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 8, 4)   # 12px left, 8px right
        layout.setSpacing(8)

        # Checkbox — signals done/not-done state
        self._checkbox = AnimatedCheckBox()
        self._checkbox.setChecked(task_data["done"])
        self._checkbox.toggled.connect(self._handle_toggle)
        layout.addWidget(self._checkbox)

        # Label — shows task text; strikethrough + muted when done
        self._label = QLabel(task_data["text"])
        self._label.setObjectName("taskLabel")
        self._label.setWordWrap(True)
        self._label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout.addWidget(self._label)

        # Delete button — public so StickyWindow can wire up its click
        # (see class docstring). Light grey by default so it reads clearly
        # against the dark card instead of blending in; turns danger-red
        # on its own hover.
        self.delete_btn = AnimatedButton(
            "✕",
            object_name="deleteBtn",
            normal_bg="transparent",
            hover_bg=C_DANGER,
            normal_fg=C_ICON,
            hover_fg=C_BG,
            radius=4,
            font_size=13,
            padding="0px",
        )
        self.delete_btn.setFixedSize(24, 24)
        layout.addWidget(self.delete_btn)

        # Apply initial visual state
        self._apply_done_style(task_data["done"])

        # Store callback
        self._on_toggle = on_toggle

    # ── Private ───────────────────────────────────────────────────────────

    def _handle_toggle(self, is_done: bool):
        """Update visual style then call the parent's on_toggle callback."""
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

    Frameless, floating always-on-top card (see __init__ for window flags).
    """

    def __init__(self):
        super().__init__()

        # ── Window flags ──────────────────────────────────────────────────
        # Qt.Tool was REMOVED — it caused Windows to auto-hide the window
        # whenever another application gained focus, and it stripped the
        # taskbar button so there was no way to bring it back.
        # Qt.WindowStaysOnTopHint keeps the widget floating above every
        # other window, which is the expected behaviour for a desktop widget.
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
        )

        # Rounded corners + drop-shadow require a transparent backing.
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Don't steal focus when the window is shown (e.g. from tray).
        # The user's current app stays active.
        self.setAttribute(Qt.WA_ShowWithoutActivating)

        self.setMinimumSize(280, 360)
        self.resize(300, 420)

        # ── Persist / restore window position ────────────────────────────
        self._settings = QSettings("StickyTasks", "StickyTasks")
        self._restore_geometry()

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
        minimize_btn = AnimatedButton(
            "−",
            object_name="titleBtn",
            normal_bg="transparent",
            hover_bg=C_SURFACE,
            normal_fg=C_TEXT_MUTED,
            hover_fg=C_TEXT_PRIMARY,
        )
        minimize_btn.setFixedSize(28, 28)
        minimize_btn.setToolTip("Minimize")
        minimize_btn.clicked.connect(self._hide_to_tray)
        layout.addWidget(minimize_btn)

        # Close button — hides to tray (does NOT quit the app)
        close_btn = AnimatedButton(
            "✕",
            object_name="closeBtn",
            normal_bg="transparent",
            hover_bg=C_DANGER,
            normal_fg=C_TEXT_MUTED,
            hover_fg=C_BG,
        )
        close_btn.setFixedSize(28, 28)
        close_btn.setToolTip("Hide to tray")
        close_btn.clicked.connect(self._hide_to_tray)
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

        add_btn = AnimatedButton(
            "+ Add",
            object_name="addBtn",
            normal_bg=C_ACCENT,
            hover_bg=C_ACCENT_HOVER,
            normal_fg=C_BG,
            hover_fg=C_BG,
            radius=10,
            font_size=13,
            font_weight="600",
            padding="8px 16px",
        )
        add_btn.clicked.connect(self._add_task)
        layout.addWidget(add_btn)

        return layout

    # ── Task list management ──────────────────────────────────────────────

    def _refresh_task_list(self):
        """
        Clear and rebuild the task list UI from self._tasks.

        Only used at startup, to load whatever was on disk without
        animating every row in. Adding/deleting a single task afterward
        uses _add_task() / _remove_task_row() instead, which touch only
        the one row that changed (needed so add/delete can animate that
        row without replaying the entrance animation on every other task).
        """
        # Remove all existing task rows (but keep the stretch at the end)
        while self._task_layout.count() > 1:
            item = self._task_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for task in self._tasks:
            row = self._create_task_row(task)
            self._task_layout.insertWidget(self._task_layout.count() - 1, row)

    def _create_task_row(self, task: dict) -> TaskItem:
        """Build a TaskItem for `task`, wired to persist and remove itself."""

        def on_toggle():
            storage.save_tasks(self._tasks)

        row = TaskItem(task, on_toggle)
        row.delete_btn.clicked.connect(lambda: self._remove_task_row(row, task))
        return row

    def _add_task(self):
        """Read the input field, create a new task, save, and animate it in."""
        text = self._input.text().strip()
        if not text:
            return   # ignore empty submissions

        task = {"text": text, "done": False}
        self._tasks.append(task)
        storage.save_tasks(self._tasks)
        self._input.clear()

        row = self._create_task_row(task)
        self._task_layout.insertWidget(self._task_layout.count() - 1, row)
        self._animate_row(row, expanding=True)

    def _remove_task_row(self, row: TaskItem, task: dict):
        """Animate `row` away, then drop `task` from the list and save."""

        def finish():
            if task in self._tasks:
                self._tasks.remove(task)
            storage.save_tasks(self._tasks)
            self._task_layout.removeWidget(row)
            row.deleteLater()

        self._animate_row(row, expanding=False, on_finished=finish)

    def _animate_row(self, row: TaskItem, *, expanding: bool, on_finished=None):
        """
        Fade + grow a newly-added row into place (expanding=True), or
        fade + collapse a row that's about to be removed (expanding=False).

        Height and opacity are animated together in a QParallelAnimationGroup
        so the row grows/shrinks and fades at the same time, instead of
        popping in/out of the list instantly.
        """
        target_height = row.sizeHint().height()
        start_height, end_height = (0, target_height) if expanding else (target_height, 0)
        start_opacity, end_opacity = (0.0, 1.0) if expanding else (1.0, 0.0)
        duration = 200 if expanding else 150   # brand guideline: 150-200ms

        opacity_effect = QGraphicsOpacityEffect(row)
        row.setGraphicsEffect(opacity_effect)
        opacity_effect.setOpacity(start_opacity)
        row.setMaximumHeight(start_height)

        group = QParallelAnimationGroup(row)

        height_anim = QVariantAnimation(group)
        height_anim.setDuration(duration)
        height_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        height_anim.setStartValue(start_height)
        height_anim.setEndValue(end_height)
        height_anim.valueChanged.connect(row.setMaximumHeight)
        group.addAnimation(height_anim)

        opacity_anim = QPropertyAnimation(opacity_effect, b"opacity", group)
        opacity_anim.setDuration(duration)
        opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        opacity_anim.setStartValue(start_opacity)
        opacity_anim.setEndValue(end_opacity)
        group.addAnimation(opacity_anim)

        if expanding:
            # Release the height cap once fully grown so the row can still
            # resize itself later (e.g. its label re-wrapping on a resize).
            group.finished.connect(lambda: row.setMaximumHeight(16_777_215))
        if on_finished:
            group.finished.connect(on_finished)

        group.start(QAbstractAnimation.DeletionPolicy.DeleteWhenStopped)

    # ── Geometry persistence ──────────────────────────────────────────────

    def _restore_geometry(self):
        """Move the window to the last known position (if saved)."""
        pos = self._settings.value("windowPos")
        if pos is not None:
            self.move(pos)

    def _save_geometry(self):
        """Persist current position so it survives restarts."""
        self._settings.setValue("windowPos", self.pos())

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
        """Reset drag state on release; save new position."""
        self._drag_pos = QPoint()
        self._save_geometry()

    # ── Window close intercept ────────────────────────────────────────────

    def closeEvent(self, event):
        """
        Intercept the close event so the window hides to the tray
        instead of quitting the application.
        """
        event.ignore()
        self._save_geometry()
        self.hide()
        # The tray icon notifies the user it's still running
        if hasattr(self, "_tray"):
            self._tray.update_toggle_label(False)
            self._tray.showMessage(
                "Sticky Tasks",
                "Still running in the system tray.",
                QSystemTrayIcon.MessageIcon.Information,
                2000,
            )

    def _hide_to_tray(self):
        """Hide the window and keep the tray label in sync."""
        self._save_geometry()
        self.hide()
        if hasattr(self, "_tray"):
            self._tray.update_toggle_label(False)

    def set_tray(self, tray):
        """
        Give the window a reference to the tray so it can update
        the Show/Hide label when hiding itself.
        """
        self._tray = tray
