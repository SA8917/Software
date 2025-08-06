import tkinter as tk
from tkinter import messagebox
import requests

class ResetPasswordView(tk.Frame):
    def __init__(self, master, on_reset_success, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.master = master
        self.on_reset_success = on_reset_success
        self.configure(bg="#2a1e37")

        self.email = tk.StringVar()
        self.otp = tk.StringVar()
        self.new_pwd = tk.StringVar()
        self.confirm_pwd = tk.StringVar()
        self.otp_verified = False
        self.username_resolved = None  # Will be set after email is verified

        self.build_ui()

    def build_ui(self):
        tk.Label(self, text="Reset Your Password", font=("Shanks Sherif", 18),
                 bg="#2a1e37", fg="white").pack(pady=20)

        tk.Label(self, text="Email Address", font=("Shanks Sherif", 14),
                 bg="#2a1e37", fg="white").pack(pady=5)
        tk.Entry(self, textvariable=self.email, font=("Shanks Sherif", 14), width=30).pack(pady=5)

        self.otp_button = tk.Button(self, text="Request OTP", command=self.request_otp,
                                    font=("Shanks Sherif", 12), bg="#5e4b8b", fg="white")
        self.otp_button.pack(pady=10)

        tk.Label(self, text="Enter OTP", font=("Shanks Sherif", 14),
                 bg="#2a1e37", fg="white").pack(pady=5)
        self.otp_entry = tk.Entry(self, textvariable=self.otp, font=("Shanks Sherif", 14), width=30)
        self.otp_entry.pack(pady=5)

        self.verify_btn = tk.Button(self, text="Verify OTP", command=self.verify_otp,
                                    font=("Shanks Sherif", 12), bg="#4CAF50", fg="white")
        self.verify_btn.pack(pady=10)

        self.resend_btn = tk.Button(self, text="Resend OTP", command=self.request_otp,
                                    font=("Shanks Sherif", 12), bg="#aa4a44", fg="white")
        self.resend_btn.pack_forget()

        # Password fields (shown only after OTP is verified)
        self.pwd_frame = tk.Frame(self, bg="#2a1e37")

        tk.Label(self.pwd_frame, text="New Password", font=("Shanks Sherif", 14),
                 bg="#2a1e37", fg="white").pack(pady=5)
        tk.Entry(self.pwd_frame, textvariable=self.new_pwd, show="*", font=("Shanks Sherif", 14), width=30).pack(pady=5)

        tk.Label(self.pwd_frame, text="Confirm Password", font=("Shanks Sherif", 14),
                 bg="#2a1e37", fg="white").pack(pady=5)
        tk.Entry(self.pwd_frame, textvariable=self.confirm_pwd, show="*", font=("Shanks Sherif", 14), width=30).pack(pady=5)

        tk.Button(self.pwd_frame, text="Reset Password", command=self.reset_password,
                  font=("Shanks Sherif", 12), bg="#5e4b8b", fg="white").pack(pady=10)

    def request_otp(self):
        email = self.email.get().strip()
        if not email:
            messagebox.showwarning("Missing", "Enter your email to get OTP.")
            return

        try:
            # Use the same endpoint, passing email as 'username' (mapped server-side)
            response = requests.post("http://localhost:5000/api/request-otp",
                                     json={"username": email})
            if response.status_code == 200:
                messagebox.showinfo("OTP Sent", "OTP sent to your registered email.")
            else:
                messagebox.showerror("Error", response.json().get("message", "Failed to send OTP."))
        except Exception as e:
            messagebox.showerror("Server Error", f"Failed to send OTP:\n{e}")

    def verify_otp(self):
        email = self.email.get().strip()
        otp = self.otp.get().strip()

        if not email or not otp:
            messagebox.showwarning("Missing", "Both email and OTP are required.")
            return

        try:
            response = requests.post("http://localhost:5000/api/verify-otp", json={
                "username": email,
                "otp": otp
            })

            if response.status_code == 200:
                self.otp_verified = True
                self.username_resolved = email  # In your backend, email is used as the key
                self.pwd_frame.pack(pady=10)
                self.resend_btn.pack_forget()
                messagebox.showinfo("OTP Verified", "OTP is valid. Enter your new password.")
            elif response.status_code == 410:
                self.resend_btn.pack(pady=5)
                messagebox.showwarning("Expired", "Your OTP has expired. Please request a new one.")
            elif response.status_code == 401:
                self.resend_btn.pack(pady=5)
                messagebox.showerror("Incorrect OTP", "The OTP you entered is incorrect.")
            else:
                self.resend_btn.pack_forget()
                messagebox.showerror("Error", response.json().get("message", "OTP verification failed."))
        except Exception as e:
            self.resend_btn.pack_forget()
            messagebox.showerror("Server Error", f"OTP verification failed:\n{e}")

    def reset_password(self):
        if not self.otp_verified:
            messagebox.showwarning("Verify OTP", "You must verify OTP before resetting password.")
            return

        new_pwd = self.new_pwd.get().strip()
        confirm_pwd = self.confirm_pwd.get().strip()

        if not new_pwd or not confirm_pwd:
            messagebox.showwarning("Missing", "Enter both password fields.")
            return
        if new_pwd != confirm_pwd:
            messagebox.showerror("Mismatch", "Passwords do not match.")
            return

        try:
            response = requests.post("http://localhost:5000/api/reset-password", json={
                "username": self.username_resolved,  # This is email-as-username
                "otp": self.otp.get().strip(),
                "new_password": new_pwd
            })
            if response.status_code == 200:
                messagebox.showinfo("Success", "Password reset successful.")
                self.on_reset_success()
            else:
                messagebox.showerror("Failed", response.json().get("message", "Could not reset password."))
        except Exception as e:
            messagebox.showerror("Server Error", f"Error resetting password:\n{e}")
