import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess

def render(root, username="User"):
    def browse_file():
        file_path = filedialog.askopenfilename(filetypes=[("MP4 files", "*.mp4")])
        entry_file.delete(0, tk.END)
        entry_file.insert(0, file_path)

    def generate_embedding():
        name = entry_name.get()
        file_path = entry_file.get()
        if not name or not file_path:
            messagebox.showerror("Error", "Please provide both name and video file.")
            return
        try:
            subprocess.run(["python", "F:/Pycharm/KavachPrime/KavachApp/ai_core/EncodeGenerator.py", name, file_path], check=True)
            messagebox.showinfo("Success", f"Embedding for {name} generated successfully.")
        except subprocess.CalledProcessError:
            messagebox.showerror("Error", "Failed to generate embedding.")

    frame = tk.Frame(root, bg="#f7f7f7")
    frame.pack(fill="both", expand=True, padx=20, pady=20)

    tk.Label(frame, text="Person's Name:", bg="#f7f7f7", font=("Shanks Sherif", 14)).pack(anchor="w", pady=5)
    entry_name = tk.Entry(frame, width=40)
    entry_name.pack(pady=5)

    tk.Label(frame, text="Select Video (.mp4):", bg="#f7f7f7", font=("Shanks Sherif", 14)).pack(anchor="w", pady=5)
    entry_file = tk.Entry(frame, width=40)
    entry_file.pack(pady=5)
    tk.Button(frame, text="Browse", command=browse_file).pack(pady=5)

    tk.Button(frame, text="Generate Embedding", bg="#575fcf", fg="white", command=generate_embedding).pack(pady=10)
