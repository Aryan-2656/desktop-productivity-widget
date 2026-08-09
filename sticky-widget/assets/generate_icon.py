"""
generate_icon.py – Bakes assets/icon.ico from the shared icon artwork.

icon.py draws the app mark on demand (used for the live tray icon), but a
taskbar/exe icon needs an actual .ico file on disk. This script renders
the mark at several sizes and writes them into one multi-resolution .ico
so Windows can pick a crisp size for the taskbar, Alt+Tab, and File
Explorer.

Run this once whenever the icon artwork in icon.py changes:
    python assets/generate_icon.py
"""

import struct
import sys
from pathlib import Path

from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from icon import render_icon  # noqa: E402  (needs sys.path tweak above)

ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)


def _pixmap_to_png_bytes(pixmap) -> bytes:
    """Encode a QPixmap as in-memory PNG bytes."""
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    pixmap.save(buffer, "PNG")
    return bytes(buffer.data())


def build_ico(sizes) -> bytes:
    """
    Assemble a multi-image .ico file from PNG-encoded frames.

    Modern Windows (Vista+) accepts PNG-compressed frames inside an .ico
    container, which keeps this simple — no manual bitmap encoding needed.
    ICO layout: 6-byte header, then one 16-byte directory entry per image,
    followed by the raw image data back-to-back.
    """
    frames = [(size, _pixmap_to_png_bytes(render_icon(size))) for size in sizes]

    header = struct.pack("<HHH", 0, 1, len(frames))  # reserved, type=icon, count

    directory = b""
    image_data = b""
    offset = 6 + 16 * len(frames)  # header + one directory entry per image

    for size, png_bytes in frames:
        width_byte = 0 if size >= 256 else size    # 0 means "256" in ICO format
        height_byte = 0 if size >= 256 else size
        directory += struct.pack(
            "<BBBBHHII",
            width_byte, height_byte,
            0,          # color palette (0 = no palette, PNG has its own)
            0,          # reserved
            1,          # color planes
            32,         # bits per pixel
            len(png_bytes),
            offset,
        )
        image_data += png_bytes
        offset += len(png_bytes)

    return header + directory + image_data


def main():
    # A QApplication is required before any QPixmap/QPainter work in Qt.
    app = QApplication.instance() or QApplication([])

    ico_bytes = build_ico(ICO_SIZES)

    out_path = Path(__file__).resolve().parent / "icon.ico"
    out_path.write_bytes(ico_bytes)
    print(f"Wrote {out_path} ({len(ico_bytes)} bytes, sizes: {ICO_SIZES})")


if __name__ == "__main__":
    main()
