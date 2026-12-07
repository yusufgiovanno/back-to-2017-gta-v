# Back to 2017 (GTA Clock)

A lightweight macOS Tkinter utility to switch your Mac's system clock to **17 August 2017 · 09:00** (useful for launching older GTA V builds) and restore network time with one click.

![GTA Clock](screenshot.png)

## Download

Download the macOS installer from [`dist/Back to 2017.dmg`](dist/Back%20to%202017.dmg), open it, and drag **Back to 2017.app** into **Applications**.

## How It Works

- **Go to 17 AUG 2017**: Disables automatic network time (`systemsetup -setusingnetworktime off`) and sets the system clock (`date 0817090017`) using a macOS administrator prompt (`osascript`).
- **Now**: Re-enables network time (`systemsetup -setusingnetworktime on`) and syncs via `sntp -sS time.apple.com`.

## Build From Source

Requires macOS with Python 3.10+ (with Tkinter) and PyInstaller:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pyinstaller
pyinstaller --clean --noconfirm "Back to 2017.spec"
```

## License

This project is licensed under the [MIT License](LICENSE).
