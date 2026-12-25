"""
AWS Builder Center daily login reminder.

Runs quietly in the background. From 10:00 PM every day it pops up a window
on top of whatever you are doing. It keeps coming back (snooze = 5 min) until
you click "Login now", which opens Builder Center and stops reminders for today.

Change REMIND_HOUR / REMIND_MINUTE below if you want a different time.
"""

import json
import time
import webbrowser
import tkinter as tk
from datetime import datetime, date
from pathlib import Path

REMIND_HOUR = 22          # 22 = 10 PM (24-hour clock)
REMIND_MINUTE = 0
SNOOZE_MINUTES = 5
URL = "https://builder.aws.com"
STATE_FILE = Path.home() / ".aws_builder_reminder.json"


def done_today() -> bool:
    try:
        return json.loads(STATE_FILE.read_text()).get("done") == str(date.today())
    except Exception:
        return False


def mark_done():
    STATE_FILE.write_text(json.dumps({"done": str(date.today())}))


def popup() -> str:
    """Show the reminder. Returns 'login' or 'snooze'."""
    result = {"choice": "snooze"}
    root = tk.Tk()
    root.title("AWS Builder Center")
    root.attributes("-topmost", True)
    root.resizable(False, False)

    w, h = 420, 220
    x = (root.winfo_screenwidth() - w) // 2
    y = (root.winfo_screenheight() - h) // 3
    root.geometry(f"{w}x{h}+{x}+{y}")

    tk.Label(root, text="⏰ It's time for AWS!", font=("Segoe UI", 20, "bold")).pack(pady=(25, 5))
    tk.Label(
        root,
        text="Log in to AWS Builder Center now\nand keep your streak alive 🔥",
        font=("Segoe UI", 12),
    ).pack(pady=5)

    def login():
        result["choice"] = "login"
        root.destroy()

    def snooze():
        root.destroy()

    row = tk.Frame(root)
    row.pack(pady=20)
    tk.Button(row, text="Login now", width=14, height=2, command=login,
              bg="#ff9900", font=("Segoe UI", 11, "bold")).pack(side="left", padx=8)
    tk.Button(row, text=f"Snooze {SNOOZE_MINUTES} min", width=14, height=2,
              command=snooze, font=("Segoe UI", 11)).pack(side="left", padx=8)

    root.protocol("WM_DELETE_WINDOW", snooze)
    root.lift()
    root.focus_force()
    root.mainloop()
    return result["choice"]


def main():
    while True:
        now = datetime.now()
        due = (now.hour, now.minute) >= (REMIND_HOUR, REMIND_MINUTE)
        if due and not done_today():
            if popup() == "login":
                webbrowser.open(URL)
                mark_done()
            else:
                time.sleep(SNOOZE_MINUTES * 60)
        else:
            time.sleep(20)


if __name__ == "__main__":
    main()
