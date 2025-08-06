import tkinter as tk
import cv2
from PIL import Image, ImageTk
from KavachApp.server.shared_frame import get_current_frame
from KavachApp.ai_core.main_ai import detect_connected_cameras

class CameraFeed(tk.Frame):
    def __init__(self, parent, cam_id, width=640, height=480, **kwargs):
        super().__init__(parent, bg="#1e1e2f", bd=2, relief="groove", **kwargs)
        self.cam_id = cam_id
        self.width = width
        self.height = height
        self.image_label = tk.Label(self, bg="#1e1e2f")
        self.image_label.pack(fill=tk.BOTH, expand=True)
        self.running = True
        self.after(0, self.update_stream)

    def update_stream(self):
        if not self.running:
            return

        try:
            frame = get_current_frame(self.cam_id)
            if frame is not None:
                img = cv2.resize(frame, (self.width, self.height))
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                img_pil = Image.fromarray(img)
                photo = ImageTk.PhotoImage(img_pil)
                self.image_label.configure(image=photo)
                self.image_label.image = photo
        except Exception as e:
            print(f"[{self.cam_id}] Error displaying frame:", e)

        self.after(30, self.update_stream)


class CameraPOVView(tk.Frame):
    def __init__(self, master, camera_list, **kwargs):
        super().__init__(master, bg="#2a1e37", **kwargs)
        self.camera_list = camera_list
        self.feed_widgets = []

        self.scroll_canvas = tk.Canvas(self, bg="#2a1e37", highlightthickness=0)
        self.scroll_frame = tk.Frame(self.scroll_canvas, bg="#2a1e37")
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.scroll_canvas.yview)
        self.scroll_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scroll_window = self.scroll_canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.scroll_canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.scroll_frame.bind("<Configure>", lambda e: self.scroll_canvas.configure(scrollregion=self.scroll_canvas.bbox("all")))
        self.scroll_canvas.bind("<Configure>", self.resize_scroll_region)

        self.build_ui()
        self.bind("<Configure>", self.responsive_resize)

    def resize_scroll_region(self, event=None):
        self.scroll_canvas.itemconfig(self.scroll_window, width=self.scroll_canvas.winfo_width())

    def responsive_resize(self, event=None):
        self.rebuild_feeds()

    def build_ui(self):
        self.rebuild_feeds()

    def rebuild_feeds(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        width = self.winfo_width() or 1280
        height = self.winfo_height() or 720
        count = len(self.camera_list)

        cam_width = width
        cam_height = height

        if count == 1:
            rows, cols = 1, 1
        elif count == 2:
            rows, cols = 1, 2
            cam_width = width // 2
        elif count == 3:
            rows, cols = 3, 1
            cam_height = height // 3
        elif count == 4:
            rows, cols = 2, 2
            cam_width = width // 2
            cam_height = height // 2
        else:
            rows, cols = count, 1
            cam_height = height // count

        for idx, cam_id in enumerate(self.camera_list):
            r = idx // cols
            c = idx % cols
            feed = CameraFeed(self.scroll_frame, cam_id, cam_width, cam_height)
            feed.grid(row=r, column=c, padx=8, pady=8)
            self.feed_widgets.append(feed)


def render(parent, username="User"):
    detected = detect_connected_cameras()
    camera_ids = list(detected.keys()) if detected else ["CAM_0"]
    view = CameraPOVView(parent, camera_ids)
    view.pack(fill="both", expand=True)


# Debug/test usage
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Kavach - Camera Feeds")
    root.geometry("1280x720")
    detected = detect_connected_cameras()
    camera_ids = list(detected.keys()) if detected else ["CAM_0"]
    CameraPOVView(root, camera_ids).pack(fill="both", expand=True)
    root.mainloop()
