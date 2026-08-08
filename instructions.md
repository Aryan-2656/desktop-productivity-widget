# Sticky Tasks — Windows Desktop Widget

## Project summary
A small sticky-note / to-do widget for the Windows desktop.
This is a first serious GitHub project for a beginner developer, so
prioritize a clean, well-commented, easy-to-extend codebase over clever
abstractions.

## Goals
- Ship a working v1 MVP end-to-end before adding any extra features.
- Produce a project that looks good on GitHub: clear README, sensible
  structure, small readable commits.
- Keep the dependency footprint small and the build easy to package into a
  single `.exe`.

## Tech stack
- **Language:** Python 3.11+
- **UI framework:** PySide6 (Qt for Python)
- **Persistence:** local JSON file (no database, no cloud sync in v1)
- **Packaging:** PyInstaller, one-file windowed build

Rationale: PySide6 gives modern-looking UI, native always-on-top /
frameless / system-tray support, and is far easier to debug for a beginner
than Electron or raw Win32.

## Core features (v1 MVP — build these, nothing more)
1. Frameless, always-on-top window styled like a floating sticky note.
2. Draggable via a custom title bar (no OS window chrome).
3. Add, check off (strike-through), and delete tasks.
4. Tasks persist locally between launches (JSON file under
   `%APPDATA%/StickyWidget/tasks.json`).
5. System tray icon with a context menu: Show/Hide, Quit.
6. Closing the window hides it to the tray instead of quitting the app.

## Explicitly out of scope for v1
Do not implement these unless asked later — resist scope creep:
- Multiple notes/boards
- Cloud sync or accounts
- Themes / light mode toggle
- Drag-to-reorder tasks
- Run-on-startup toggle
- Due dates, reminders, or notifications

## Visual design
Dark, rounded "floating card" aesthetic:
- Window background: deep charcoal `#1e1e2e`, rounded corners (~14px radius),
  soft drop shadow.
- Accent color: soft mauve `#cba6f7`, used for the add button and focused
  input border.
- Completed-task color: muted gray `#6c7086` with strikethrough text.
- Checkbox "checked" color: soft green `#a6e3a1`.
- Body text: `#cdd6f4` on the dark background.
- Title bar: minimal, just a "Tasks" label plus minimize/close buttons that
  hide the window rather than closing the app.
- Font: system default (Segoe UI on Windows) at ~13px for body text.

## Suggested project structure
```
sticky-widget/
├── src/
│   ├── main.py          # entry point, creates QApplication + tray
│   ├── ui.py             # StickyWindow, TaskItem widgets, stylesheet
│   ├── storage.py        # load_tasks() / save_tasks() JSON persistence
│   └── tray.py           # QSystemTrayIcon wrapper + generated icon
├── assets/
│   └── icon.ico           # optional custom tray/app icon
├── requirements.txt
├── .gitignore
├── README.md
└── LICENSE
```

## Data model
Each task is a small dict/object:
```json
{ "text": "Buy milk", "done": false }
```
The full task list is stored as a JSON array in
`%APPDATA%/StickyWidget/tasks.json`, rewritten on every add/toggle/delete.

## Build order (do these in order, verify each step works before moving on)
1. Get a plain PySide6 window rendering on screen.
2. Convert it to frameless, always-on-top, with the dark card stylesheet.
3. Add draggable title bar behavior.
4. Add the task list UI: add/check/delete a task, no persistence yet.
5. Wire up JSON load/save so tasks survive a restart.
6. Add the system tray icon and hide-on-close behavior.
7. Write the README (with a real screenshot/GIF) and package a `.exe` with
   PyInstaller.
8. Tag a `v1.0` GitHub Release with the built `.exe` attached.

## Definition of done for v1
- Running `python src/main.py` opens a dark, frameless, draggable, always-
  on-top sticky note.
- Tasks can be added, checked off, and deleted, and survive an app restart.
- Closing the window hides it; it's reachable again from the tray icon.
- `pyinstaller` produces a working single-file `.exe`.
- README documents setup, run, and build steps with a screenshot.

