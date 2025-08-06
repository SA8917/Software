import tkinter as tk
from tkinter import messagebox
import requests

class LoginView(tk.Frame):
    def __init__(self, master, on_success_callback, show_signup_callback, show_reset_callback,root = None, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.master = master
        self.root_window = root
        self.on_success_callback = on_success_callback
        self.show_signup_callback = show_signup_callback
        self.show_reset_callback = show_reset_callback
        root = root
        self.configure(bg="#2a1e37")  # Purple theme

        # --- Title ---
        tk.Label(self, text="Login to Kavach", font=("Shanks Sherif", 18),
                 bg="#2a1e37", fg="white").pack(pady=(30, 10))

        # --- Username Entry ---
        self.username_entry = tk.Entry(self, font=("Shanks Sherif", 14), width=30)
        self.username_entry.insert(0, "Username")
        self.username_entry.bind("<FocusIn>", self._clear_username_placeholder)
        self.username_entry.pack(pady=10)

        # --- Password Entry ---
        self.password_entry = tk.Entry(self, show="*", font=("Shanks Sherif", 14), width=30)
        self.password_entry.pack(pady=10)

        # --- Login Button ---
        tk.Button(self, text="Login", command=self.verify_credentials,
                  font=("Shanks Sherif", 14), bg="#5e4b8b", fg="white").pack(pady=20)

        # --- Error Label ---
        self.error_label = tk.Label(self, text="", font=("Shanks Sherif", 12),
                                    fg="red", bg="#2a1e37")
        self.error_label.pack()

        # --- Sign up Button (Initially hidden) ---
        self.signup_button = tk.Button(self, text="New User? Sign Up",
                                       command=self.show_signup_callback,
                                       font=("Shanks Sherif", 12), bg="#2a1e37", fg="white", borderwidth=0)
        self.signup_button.pack(pady=(10, 2))
        self.signup_button.pack_forget()

        # --- Reset password Button (Initially hidden) ---
        self.reset_button = tk.Button(self, text="Forgot Password? Reset it",
                                      command=self.show_reset_callback,
                                      font=("Shanks Sherif", 12), bg="#2a1e37", fg="white", borderwidth=0)
        self.reset_button.pack(pady=(2, 10))
        self.reset_button.pack_forget()

        self.fade_in()

    def _clear_username_placeholder(self, event):
        if self.username_entry.get() == "Username":
            self.username_entry.delete(0, tk.END)

    def verify_credentials(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password or username == "Username":
            messagebox.showwarning("Empty Fields", "Please enter both username and password.")
            return

        try:
            response = requests.post("http://localhost:5000/api/login",
                                     json={"username": username, "password": password})
            if response.status_code == 200 and response.json().get("success"):
                self.on_success_callback(username)
            else:
                self.error_label.config(text="Invalid username or password.")
                self.signup_button.pack(pady=(10, 2))
                self.reset_button.pack(pady=(2, 10))
        except Exception as e:
            messagebox.showerror("Server Error", f"Could not reach authentication server.\n{e}")

    def fade_in(self):
        if not self.root_window:
            return  # No fade if root not provided
        alpha = 0.0
        self.root_window.attributes("-alpha", alpha)
        while alpha < 1.0:
            alpha += 0.05
            self.root_window.attributes("-alpha", alpha)
            self.root_window.update()
            self.root_window.after(10)

