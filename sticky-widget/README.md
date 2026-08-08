# Sticky Tasks

A tiny sticky note that lives on your desktop.

![screenshot](assets/screenshot.png)

---

## Features

- 📋 Add, check off, and delete tasks
- 💾 Tasks persist between restarts (saved locally — no cloud, no accounts)
- 🖤 Dark, frameless floating card (draggable anywhere on screen)
- 🔔 Hides to the system tray when closed — always available, never in the way

---

## Setup

### Prerequisites

- Python 3.11 or newer
- pip

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## Run

```bash
python src/main.py
```

The widget will appear on your desktop. Drag it by the title bar to reposition it.

---

## Where tasks are saved

Tasks are stored in a local JSON file at:

```
%APPDATA%\StickyWidget\tasks.json
```

(On Windows, `%APPDATA%` is usually `C:\Users\<you>\AppData\Roaming`)

---

## Build a single `.exe` (optional)

[PyInstaller](https://pyinstaller.org/) packages the app into one standalone executable — no Python install required on the target machine.

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "StickyTasks" src/main.py
```

The `.exe` will be in the `dist/` folder.

> **Tip:** Add `--icon assets/icon.ico` once you have a custom icon file.

---

## Project structure

```
sticky-widget/
├── src/
│   ├── main.py       # entry point — QApplication + tray setup
│   ├── ui.py         # StickyWindow, TaskItem, color tokens, stylesheet
│   ├── storage.py    # load_tasks() / save_tasks() JSON helpers
│   └── tray.py       # system tray icon (drawn in code)
├── assets/
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## License

[MIT](LICENSE)
