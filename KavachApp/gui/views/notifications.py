# KavachApp/gui/views/notifications.py

import tkinter as tk
from tkinter import ttk
from KavachApp.ai_core.alert_bus import get_alert_log


def fade_in(widget, alpha=0.0, step=0.05):
    # Only works if widget is a toplevel/root
    if alpha < 1.0:
        widget.attributes("-alpha", alpha)
        widget.after(30, lambda: fade_in(widget, alpha + step))
    else:
        widget.attributes("-alpha", 1.0)


def render(root, username="User", on_back=None):
    for widget in root.winfo_children():
        widget.destroy()

    # Optional fade-in (only works if `root` is root window)
    try:
        fade_in(root.winfo_toplevel())
    except Exception:
        pass

    frame = tk.Frame(root, bg="#f7f7f7")
    frame.pack(fill="both", expand=True)

    # --- Header ---
    header = tk.Frame(frame, bg="#2c2c54")
    header.pack(fill="x")

    tk.Label(header, text="📢 Alert Notifications", font=("Shanks Sherif", 18), bg="#2c2c54", fg="white").pack(pady=10)

    # --- Back Button ---
    if on_back:
        tk.Button(
            header, text="⬅ Back", bg="#706fd3", fg="white", font=("Shanks Sherif", 12),
            command=on_back
        ).pack(side="right", padx=10, pady=10)

    # --- Scrollable Alert List ---
    canvas = tk.Canvas(frame, bg="#f7f7f7", highlightthickness=0)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas, bg="#f7f7f7")

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # --- Load Alerts ---
    alerts = get_alert_log()
    if not alerts:
        tk.Label(scroll_frame, text="No alerts available.", bg="#f7f7f7", fg="gray",
                 font=("Helvetica", 12)).pack(pady=20)
    else:
        for alert in reversed(alerts):  # Most recent on top
            color = {"LOW": "green", "MEDIUM": "#ffa502", "HIGH": "red"}.get(alert["severity"], "black")
            alert_text = f"[{alert['timestamp']}] ({alert['camera_id']}) {alert['message']}"

            label = tk.Label(
                scroll_frame, text=alert_text, bg="#f7f7f7", fg=color,
                font=("Courier New", 11), anchor="w", justify="left", wraplength=900
            )
            label.pack(pady=4, padx=10, fill="x")
