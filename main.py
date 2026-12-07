import datetime
import subprocess
import threading
import tkinter as tk
from pathlib import Path

TARGET_STAMP = "0817090017"  # MMddHHmmYY -> Aug 17, 2017 09:00
TARGET_TEXT = "17 AUG 2017 · 09:00"

CMD_PAST = (
    "/usr/sbin/systemsetup -setusingnetworktime off >/dev/null 2>&1; "
    f"/bin/date {TARGET_STAMP}"
)
CMD_NOW = (
    "/usr/sbin/systemsetup -setusingnetworktime on >/dev/null 2>&1; "
    "/usr/bin/sntp -sS time.apple.com"
)

# Palette
BG = "#0c0d0f"
PANEL = "#15171a"
LINE = "#2a2d32"
TEXT = "#f2f2f2"
MUTED = "#7d828b"
GREEN = "#6fc04a"
GREEN_H = "#86d661"
RED = "#e5484d"

ICON_PATH = Path(__file__).with_name("icon.png")


def run_admin(shell_cmd: str) -> subprocess.CompletedProcess:
    escaped = shell_cmd.replace("\\", "\\\\").replace('"', '\\"')
    script = f'do shell script "{escaped}" with administrator privileges'
    return subprocess.run(["osascript", "-e", script], capture_output=True, text=True)


class FlatButton(tk.Label):
    def __init__(self, master, text, command, primary=True, **kw):
        self.primary = primary
        self.base_bg = GREEN if primary else PANEL
        self.hover_bg = GREEN_H if primary else LINE
        self.fg = "#0c0d0f" if primary else TEXT
        super().__init__(
            master, text=text.upper(), bg=self.base_bg, fg=self.fg,
            font=("Helvetica Neue", 12, "bold"), pady=13, cursor="pointinghand",
            highlightthickness=1,
            highlightbackground=GREEN if primary else LINE,
            **kw,
        )
        self.command = command
        self.enabled = True
        self.bind("<Enter>", lambda e: self.enabled and self.config(bg=self.hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self.base_bg))
        self.bind("<Button-1>", lambda e: self.enabled and self.command())

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        self.config(
            bg=self.base_bg,
            fg=self.fg if enabled else MUTED,
            cursor="pointinghand" if enabled else "arrow",
        )


class GTAClockApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("GTA Clock")
        root.configure(bg=BG)
        root.geometry("400x330")
        root.resizable(False, False)
        self.set_icon()

        # Header
        header = tk.Frame(root, bg=BG)
        header.pack(fill="x", padx=28, pady=(24, 0))
        tk.Label(header, text="GTA", bg=BG, fg=GREEN,
                 font=("Impact", 20)).pack(side="left")
        tk.Label(header, text=" CLOCK", bg=BG, fg=TEXT,
                 font=("Impact", 20)).pack(side="left")
        tk.Frame(root, bg=GREEN, height=2).pack(fill="x", padx=28, pady=(8, 0))

        # Clock panel
        panel = tk.Frame(root, bg=PANEL, highlightthickness=1, highlightbackground=LINE)
        panel.pack(fill="x", padx=28, pady=18)
        self.time_var = tk.StringVar()
        self.date_var = tk.StringVar()
        tk.Label(panel, textvariable=self.time_var, bg=PANEL, fg=TEXT,
                 font=("Impact", 46)).pack(pady=(14, 0))
        tk.Label(panel, textvariable=self.date_var, bg=PANEL, fg=MUTED,
                 font=("Helvetica Neue", 11, "bold")).pack(pady=(0, 14))

        # Buttons
        row = tk.Frame(root, bg=BG)
        row.pack(fill="x", padx=28)
        row.columnconfigure(0, weight=3, uniform="b")
        row.columnconfigure(1, weight=2, uniform="b")
        self.btn_past = FlatButton(row, f"Go to {TARGET_TEXT.split(' ·')[0]}",
                                   lambda: self.run(CMD_PAST, "Time travelled"))
        self.btn_past.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.btn_now = FlatButton(row, "Now", lambda: self.run(CMD_NOW, "Back to real time"),
                                  primary=False)
        self.btn_now.grid(row=0, column=1, sticky="ew", padx=(5, 0))

        # Status
        status = tk.Frame(root, bg=BG)
        status.pack(fill="x", padx=28, pady=(16, 0))
        self.dot = tk.Label(status, text="●", bg=BG, fg=MUTED, font=("Helvetica Neue", 10))
        self.dot.pack(side="left")
        self.status_var = tk.StringVar(value="Ready")
        self.status_lbl = tk.Label(status, textvariable=self.status_var, bg=BG, fg=MUTED,
                                   font=("Helvetica Neue", 11), wraplength=320, justify="left")
        self.status_lbl.pack(side="left", padx=(6, 0))

        self.tick()

    def set_icon(self) -> None:
        # Sets the Dock icon on macOS (windows have no title-bar icon there).
        try:
            self.icon = tk.PhotoImage(file=str(ICON_PATH))
            self.root.iconphoto(True, self.icon)
        except tk.TclError:
            pass  # no icon.png next to the script

    def tick(self) -> None:
        now = datetime.datetime.now()
        self.time_var.set(now.strftime("%H:%M:%S"))
        self.date_var.set(now.strftime("%A · %d %B %Y").upper())
        self.root.after(500, self.tick)

    def set_status(self, msg: str, color: str = MUTED) -> None:
        self.status_var.set(msg)
        self.status_lbl.config(fg=color)
        self.dot.config(fg=color)

    def set_busy(self, busy: bool) -> None:
        self.btn_past.set_enabled(not busy)
        self.btn_now.set_enabled(not busy)

    def run(self, cmd: str, ok_msg: str) -> None:
        self.set_busy(True)
        self.set_status("Waiting for password…")

        def worker():
            res = run_admin(cmd)
            self.root.after(0, lambda: self.finish(res, ok_msg))

        threading.Thread(target=worker, daemon=True).start()

    def finish(self, res: subprocess.CompletedProcess, ok_msg: str) -> None:
        self.set_busy(False)
        if res.returncode == 0:
            self.set_status(ok_msg, GREEN)
        elif "User canceled" in res.stderr:
            self.set_status("Cancelled")
        else:
            self.set_status(res.stderr.strip() or "Something went wrong", RED)


if __name__ == "__main__":
    app_root = tk.Tk()
    GTAClockApp(app_root)
    app_root.mainloop()