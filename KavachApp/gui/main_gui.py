import tkinter as tk
from KavachApp.gui.views.login_view import LoginView
from KavachApp.gui.views.sign_up import SetPasswordView
from KavachApp.gui.views.reset_password import ResetPasswordView
from KavachApp.gui.views import dashboard
from KavachApp.gui.views import notifications  # ✅ Correct import for notifications view


def main():
    root = tk.Tk()
    root.title("Kavach AI Surveillance System")
    root.geometry("1024x720")
    root.configure(bg="#2a1e37")  # Purple theme

    container = tk.Frame(root, bg="#2a1e37")
    container.pack(fill="both", expand=True)

    def show_dashboard(username):
        for widget in container.winfo_children():
            widget.destroy()
        dashboard.render(
            container,
            handle_logout=show_login,
            username=username,
            show_notifications=show_notifications  # ✅ Hook for notification navigation
        )

    def show_signup():
        for widget in container.winfo_children():
            widget.destroy()
        signup_view = SetPasswordView(container, on_password_set_callback=show_login)
        signup_view.pack(fill="both", expand=True)

    def show_reset_password():
        for widget in container.winfo_children():
            widget.destroy()
        reset_view = ResetPasswordView(container, on_reset_success=show_login)
        reset_view.pack(fill="both", expand=True)

    def show_notifications():
        for widget in container.winfo_children():
            widget.destroy()
        notifications.render(container, on_back=show_dashboard)  # ✅ Notifications screen

    def show_login():
        for widget in container.winfo_children():
            widget.destroy()
        login_view = LoginView(
            container,
            on_success_callback=show_dashboard,
            show_signup_callback=show_signup,
            show_reset_callback=show_reset_password
        )
        login_view.pack(fill="both", expand=True)

    show_login()
    root.mainloop()


if __name__ == "__main__":
    main()
