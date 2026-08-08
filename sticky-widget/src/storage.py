"""
storage.py – JSON persistence for Sticky Tasks.

Responsibilities:
  - Find (or create) the save directory at %APPDATA%/StickyWidget/
  - load_tasks()  → list[dict]  — called once at startup
  - save_tasks()  → None        — called after every add / toggle / delete

Data format on disk (tasks.json):
  [
    { "text": "Buy milk", "done": false },
    { "text": "Read docs", "done": true }
  ]
"""

import json
import os
from pathlib import Path


# ── Path helpers ──────────────────────────────────────────────────────────────

def _get_save_path() -> Path:
    """
    Return the full path to tasks.json.

    On Windows, %APPDATA% points to something like:
      C:\\Users\\<user>\\AppData\\Roaming
    We store our file at:
      C:\\Users\\<user>\\AppData\\Roaming\\StickyWidget\\tasks.json
    """
    app_data = os.environ.get("APPDATA", Path.home())  # fallback to home on non-Windows
    save_dir = Path(app_data) / "StickyWidget"
    save_dir.mkdir(parents=True, exist_ok=True)        # create folder if it doesn't exist
    return save_dir / "tasks.json"


# ── Public API ────────────────────────────────────────────────────────────────

def load_tasks() -> list[dict]:
    """
    Load tasks from disk and return them as a list of dicts.

    Returns an empty list if the file doesn't exist yet or is corrupt.
    Each task looks like: { "text": "...", "done": False }
    """
    path = _get_save_path()

    if not path.exists():
        return []  # first run — no file yet

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Basic validation: must be a list
        if isinstance(data, list):
            return data
    except (json.JSONDecodeError, OSError):
        # Corrupted or unreadable file — start fresh rather than crashing
        pass

    return []


def save_tasks(tasks: list[dict]) -> None:
    """
    Write the full task list to disk, replacing whatever was there before.

    Called after every add, toggle, or delete so the file is always up-to-date.
    `tasks` is a list of dicts: [{ "text": "...", "done": bool }, ...]
    """
    path = _get_save_path()

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
    except OSError as e:
        # Soft-fail: print a warning but don't crash the app
        print(f"[StickyTasks] Warning: could not save tasks — {e}")
