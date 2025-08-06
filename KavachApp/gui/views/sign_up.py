import tkinter as tk
from tkinter import messagebox
import requests


class SetPasswordView(tk.Frame):
    def __init__(self, master, on_password_set_callback, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.master = master
        self.on_password_set_callback = on_password_set_callback
        self.configure(bg="#2a1e37")

        tk.Label(self, text="Get Secured By Kavach", font=("Shanks Sherif", 18),
                 bg="#2a1e37", fg="white").pack(pady=(30, 10))

        tk.Label(self, text="Sign Up", font=("Shanks Sherif", 16),
                 bg="#2a1e37", fg="white").pack(pady=(0, 20))

        self.username_entry = tk.Entry(self, font=("Shanks Sherif", 14), width=30)
        self.username_entry.insert(0, "Username")
        self.username_entry.pack(pady=10)

        tk.Label(self, text="Email Address", font=("Shanks Sherif", 14),
                 bg="#2a1e37", fg="white").pack(pady=5)
        self.email_entry = tk.Entry(self, font=("Shanks Sherif", 14), width=30)
        self.email_entry.insert(0, "example@gmail.com")
        self.email_entry.pack(pady=5)

        tk.Label(self, text="Enter Password", font=("Shanks Sherif", 16),
                 bg="#2a1e37", fg="white").pack(pady=10)
        self.password_entry = tk.Entry(self, show="*", font=("Shanks Sherif", 14), width=30)
        self.password_entry.pack(pady=10)

        tk.Label(self, text="Confirm Password", font=("Shanks Sherif", 16),
                 bg="#2a1e37", fg="white").pack(pady=10)
        self.confirm_entry = tk.Entry(self, show="*", font=("Shanks Sherif", 14), width=30)
        self.confirm_entry.pack(pady=10)

        tk.Button(self, text="Create Account", command=self.save_credentials,
                  font=("Shanks Sherif", 14), bg="#5e4b8b", fg="white").pack(pady=20)

    def save_credentials(self):
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        pwd = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not username or not email or not pwd or not confirm:
            messagebox.showwarning("Empty Fields", "All fields are required.")
            return
        if pwd != confirm:
            messagebox.showerror("Mismatch", "Passwords do not match.")
            return
        if "@" not in email or "." not in email:
            messagebox.showerror("Invalid Email", "Enter a valid email address.")
            return

        try:
            response = requests.post("http://localhost:5000/api/signup",
                                     json={"username": username, "password": pwd, "email": email})
            if response.status_code == 200 and response.json().get("success"):
                messagebox.showinfo("Success", "Account created successfully.")
                self.on_password_set_callback()
            else:
                messagebox.showerror("Error", response.json().get("message", "Signup failed."))
        except Exception as e:
            messagebox.showerror("Error", f"Server error:\n{e}")
