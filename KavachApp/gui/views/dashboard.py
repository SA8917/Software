import tkinter as tk
from tkinter import messagebox
from KavachApp.gui.views import camera_pov, controls, notifications, add_person_view


def render(root, handle_logout=None, username="User", show_notifications=None):
    for widget in root.winfo_children():
        widget.destroy()

    nav = tk.Frame(root, bg="#2c2c54")
    nav.pack(side="top", fill="x")

    content = tk.Frame(root, bg="#f7f7f7")
    content.pack(fill="both", expand=True)

    welcome = tk.Label(nav, text=f"Welcome {username}", bg="#2c2c54", fg="white", font=("Shanks Sherif", 14))
    welcome.pack(side="left", padx=20, pady=10)


    def load_view(view_module, view_key=None, pass_back=False):
        for widget in content.winfo_children():
            widget.destroy()

        key = view_key or view_module.__name__

        if key == "controls":
            from KavachApp.gui.views.controls import AIControlPanel
            view = AIControlPanel(content, username=username, on_back=lambda: render(root, handle_logout, username))
            view.pack(fill="both", expand=True)

        elif key == "notifications":
            from KavachApp.gui.views.notifications import render as notif_render
            notif_frame = tk.Frame(content, bg="#f7f7f7")
            notif_render(notif_frame, username=username, on_back=lambda: render(root, handle_logout, username))
            notif_frame.pack(fill="both", expand=True)

        else:
            view_module.render(content, username=username)

    def confirm_logout():
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to log out?"):
            if handle_logout:
                handle_logout()

    btn_style = {"padx": 10, "pady": 10}
    tk.Button(nav, text="Live Camera", bg="#575fcf", fg="white",
              command=lambda: load_view(camera_pov)).pack(side="left", **btn_style)

    tk.Button(nav, text="Controls", bg="#575fcf", fg="white",
              command=lambda: load_view(controls, view_key="controls")).pack(side="left", **btn_style)

    tk.Button(nav, text="Notifications", bg="#ffb142", fg="black",
              command=lambda: load_view(notifications, view_key="notifications")).pack(side="left", **btn_style)

    tk.Button(nav, text="Add New Person", bg="#00b894", fg="white",
              command=lambda: load_view(add_person_view, pass_back=True)).pack(side="left", **btn_style)

    tk.Button(nav, text="LogOut", bg="#d63031", fg="white", command=confirm_logout).pack(side="left", **btn_style)


    load_view(camera_pov)
