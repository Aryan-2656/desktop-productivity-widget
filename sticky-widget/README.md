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

## Get the app

### Option A: Download (easiest, no Python needed)

Grab the latest `StickyTasks.exe` from the [Releases page](https://github.com/Aryan-2656/desktop-productivity-widget/releases/latest)
and double-click it — that's the whole install. It behaves like any
other Windows app: shows up in the taskbar with its own icon, and
closing it just hides it to the system tray.

Want a Desktop/Start Menu shortcut instead of launching the `.exe`
directly each time? Clone this repo, drop the downloaded `.exe` into
`sticky-widget\dist\`, and run `install_shortcut.bat` — see Option B
below for what that script does.

### Option B: Build it yourself from source

You need Python installed to *build* Sticky Tasks, but not to *use* it —
once it's built, the result is the same standalone `.exe` as Option A.

1. **Build it** (one time):
   ```bash
   build.bat
   ```
   This installs the few dependencies it needs and produces
   `dist\StickyTasks.exe` — a single file, no Python required to run it.

2. **Install the shortcut** (one time):
   ```bash
   install_shortcut.bat
   ```
   Adds a "Sticky Tasks" shortcut to your Desktop and Start Menu, with
   its icon, pointing at the `.exe` you just built.

You can move the whole `sticky-widget` folder anywhere first (a Program
Files-style location, another drive, etc.) — just build and install the
shortcut *after* it's in its final spot, since the shortcut points at
wherever `dist\StickyTasks.exe` was when you ran `install_shortcut.bat`.

---

## Run from source (for development)

If you're changing the code, run it directly instead of rebuilding the
`.exe` every time:

```bash
pip install -r requirements.txt
python src/main.py
```

---

## Where tasks are saved

Tasks are stored in a local JSON file at:

```
%APPDATA%\StickyWidget\tasks.json
```

(On Windows, `%APPDATA%` is usually `C:\Users\<you>\AppData\Roaming`)

---

## Under the hood: what `build.bat` runs

[PyInstaller](https://pyinstaller.org/) packages the app into one standalone executable:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "StickyTasks" ^
    --icon assets/icon.ico --add-data "assets;assets" src/main.py
```

`--icon` bakes the icon into the `.exe` itself (so the shortcut doesn't
need a separate `.ico` file); `--add-data` bundles the `assets/` folder
into the executable so the app can still load it at runtime if needed.

---

## Project structure

```
sticky-widget/
├── src/
│   ├── main.py       # entry point — QApplication + tray setup
│   ├── ui.py         # StickyWindow, TaskItem, color tokens, stylesheet
│   ├── storage.py    # load_tasks() / save_tasks() JSON helpers
│   ├── tray.py       # system tray icon
│   └── icon.py       # shared app icon artwork (tray + taskbar)
├── assets/
│   ├── icon.ico            # baked taskbar/exe icon (see generate_icon.py)
│   └── generate_icon.py    # regenerates icon.ico from src/icon.py
├── build.bat               # builds dist\StickyTasks.exe
├── install_shortcut.bat    # adds Desktop + Start Menu shortcuts
├── install_shortcut.ps1    # (the actual shortcut-creation logic)
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## License

[MIT](LICENSE)
