# KavachApp/server/shared_frame.py

import threading

# Dictionary to hold the latest frame for each camera
_current_frames = {}
lock = threading.Lock()

def update_current_frame(camera_id, frame):
    """
    Update the latest frame for a specific camera.
    """
    with lock:
        _current_frames[camera_id] = frame.copy()

def get_current_frame(camera_id):
    """
    Retrieve the latest frame for a specific camera.
    """
    with lock:
        frame = _current_frames.get(camera_id)
        return frame.copy() if frame is not None else None
