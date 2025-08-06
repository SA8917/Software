import tkinter as tk
import requests
from tkinter import messagebox
from tkinter import filedialog
import os

def fade_in(widget, alpha=0.0, step=0.05):
    if alpha < 1.0:
        try:
            widget.attributes("-alpha", alpha)
            widget.after(30, lambda: fade_in(widget, alpha + step))
        except Exception:
            pass
    else:
        try:
            widget.attributes("-alpha", 1.0)
        except Exception:
            pass


class AIControlPanel(tk.Frame):
    def __init__(self, master, username, on_back=None, *args, **kwargs):
        super().__init__(master, bg="#2a1e37", *args, **kwargs)
        self.username = username
        self.on_back = on_back
        btn = tk.Button(
            self,
            text="Select Recording Folder",
            command=self.choose_recording_folder,
            font=("Shanks Sherif", 12),
            bg="#5e4b8b",
            fg="white"
        )
        btn.pack(pady=10)
        self.create_recording_duration_slider()

        self.after(1, lambda: fade_in(self.winfo_toplevel()))

        # --- Top Header with Back Button ---
        header = tk.Frame(self, bg="#2a1e37")
        header.pack(fill="x", pady=(10, 0))

        if self.on_back:
            back_btn = tk.Button(
                header, text="⬅ Back", font=("Shanks Sherif", 12),
                bg="#706fd3", fg="white", command=self.on_back
            )
            back_btn.pack(side="right", padx=10)

        tk.Label(
            header, text="AI Module Controls", font=("Shanks Sherif", 16),
            fg="white", bg="#2a1e37"
        ).pack(side="left", padx=20)

        # --- Sliders ---
        self.create_slider("Face Confidence Threshold", "face_confidence", 0.6)
        self.create_slider("Weapon Detection Threshold", "weapon_threshold", 0.5)

        # --- Toggles ---
        self.create_toggle("Enable Face Detection", "face_enabled", default=True)
        self.create_toggle("Enable Weapon Detection", "weapon_enabled", default=True)

    def create_slider(self, label_text, key, default):
        label = tk.Label(self, text=label_text, font=("Shanks Sherif", 14), fg="white", bg="#2a1e37")
        label.pack(pady=(10, 0))

        slider = tk.Scale(
            self,
            from_=0.0,
            to=1.0,
            resolution=0.01,
            orient=tk.HORIZONTAL,
            length=300,
            bg="#2a1e37",
            fg="white",
            highlightthickness=0,
            troughcolor="#5e4b8b",
            command=lambda val, k=key: self.on_slider_change(k, val)
        )
        slider.set(default)
        slider.pack(pady=(0, 10))

        self.fetch_threshold(key, slider)

    def create_toggle(self, label_text, key, default=False):
        var = tk.BooleanVar(value=default)

        def on_toggle():
            val = var.get()
            try:
                response = requests.post("http://localhost:5000/api/set-toggle", json={
                    "username": self.username,
                    "key": key,
                    "value": val
                })
                if response.status_code == 200:
                    messagebox.showinfo("Success", f"{label_text} {'enabled' if val else 'disabled'}.")
                else:
                    messagebox.showerror("Error", response.json().get("message", "Toggle failed."))
            except Exception as e:
                messagebox.showerror("Error", str(e))

        cb = tk.Checkbutton(self, text=label_text, variable=var, command=on_toggle,
                            bg="#2a1e37", fg="white", selectcolor="#2a1e37",
                            font=("Shanks Sherif", 12), activebackground="#2a1e37")
        cb.pack(pady=(5, 10))

    def fetch_threshold(self, key, slider):
        try:
            response = requests.get("http://localhost:5000/api/get-threshold", params={
                "username": self.username,
                "key": key
            })
            if response.status_code == 200:
                value = response.json().get("value")
                if value is not None:
                    slider.set(value)
        except Exception as e:
            print(f"[ERROR] Failed to fetch threshold for {key}:", e)

    def on_slider_change(self, key, val):
        try:
            response = requests.post("http://localhost:5000/api/set-threshold", json={
                "username": self.username,
                "key": key,
                "value": float(val)
            })
            if response.status_code != 200:
                print(f"[WARN] Slider update failed for {key}")
        except Exception as e:
            print(f"[ERROR] Slider update exception for {key}:", e)

    def choose_recording_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            try:
                response = requests.post("http://localhost:5000/api/set-recording-path", json={
                    "username": self.username,
                    "path": folder_selected
                })
                if response.status_code == 200:
                    messagebox.showinfo("Success", f"Recording folder set to:\n{folder_selected}")
                else:
                    messagebox.showerror("Error", response.json().get("message", "Failed to set recording folder."))
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def create_recording_duration_slider(self):
        label = tk.Label(self, text="Recording Duration (seconds)", font=("Shanks Sherif", 14), fg="white",
                         bg="#2a1e37")
        label.pack(pady=(10, 0))

        slider = tk.Scale(
            self,
            from_=5,
            to=60,
            resolution=1,
            orient=tk.HORIZONTAL,
            length=300,
            bg="#2a1e37",
            fg="white",
            highlightthickness=0,
            troughcolor="#5e4b8b",
            command=lambda val: self.update_recording_duration(int(val))
        )
        slider.set(10)
        slider.pack(pady=(0, 10))

    def update_recording_duration(self, duration):
        try:
            response = requests.post("http://localhost:5000/api/set-recording-duration", json={
                "username": self.username,
                "duration": duration
            })
            if response.status_code != 200:
                messagebox.showerror("Error", "Failed to update recording duration.")
        except Exception as e:
            print(f"[ERROR] Failed to update duration: {e}")


# Render wrapper
def render(parent, username="User", on_back=None):
    panel = AIControlPanel(parent, username=username, on_back=on_back)
    panel.pack(fill="both", expand=True)
