"""
icon.py – Shared app icon artwork for Sticky Tasks.

Single source of truth for the "rounded square + folded corner" mark used
by both the system tray (tray.py, drawn fresh every run) and the static
assets/icon.ico file (baked once by assets/generate_icon.py for the
taskbar icon and the packaged .exe).

Keeping one drawing function means the tray icon and the taskbar icon can
never drift apart visually.
"""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPixmap

# Same two-color palette as the rest of the UI (see ui.py C_BG / C_ACCENT).
# Duplicated as plain constants (not imported from ui.py) to avoid a
# circular import between ui.py and icon.py.
BG = "#1e1e1e"
ACCENT = "#0078d4"


def render_icon(size: int) -> QPixmap:
    """
    Draw the Sticky Tasks mark at `size` x `size` pixels:
      - Rounded square filled with `BG`.
      - A small folded corner in `ACCENT`, echoing a physical sticky note.

    Returns a QPixmap with a transparent background, ready to hand to
    QIcon or QSystemTrayIcon.
    """
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    margin = max(1, round(size * 0.03))
    radius = size * 0.22
    fold = size * 0.32  # size of the folded-corner triangle

    card_rect = QRectF(margin, margin, size - 2 * margin, size - 2 * margin)

    body_path = QPainterPath()
    body_path.addRoundedRect(card_rect, radius, radius)

    # Clip to the rounded-square silhouette so the accent triangle we draw
    # over the top-right corner can't poke out past the rounded edge.
    painter.setClipPath(body_path)

    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(BG))
    painter.drawPath(body_path)

    # ── Folded corner: an accent triangle laid over the top-right corner,
    #    reading as a physical sticky note's peeled-back corner ─────────
    fold_path = QPainterPath()
    fold_path.moveTo(card_rect.right() - fold, card_rect.top())
    fold_path.lineTo(card_rect.right(), card_rect.top())
    fold_path.lineTo(card_rect.right(), card_rect.top() + fold)
    fold_path.closeSubpath()

    painter.setBrush(QColor(ACCENT))
    painter.drawPath(fold_path)

    painter.end()
    return pixmap


def make_icon() -> QIcon:
    """Build a multi-resolution QIcon from render_icon() for crisp scaling."""
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(render_icon(size))
    return icon
