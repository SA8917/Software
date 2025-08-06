import os
import cv2
import threading
import time
from datetime import datetime
from ultralytics import YOLO
from KavachApp.ai_core.posture_module import detect_posture
from KavachApp.ai_core.suspicious_behavior import update_suspicion_timer
from KavachApp.ai_core.alert_bus import push_alert
from KavachApp.ai_core.face_module import recognize_faces
from KavachApp.ai_core.weapon_module import detect_weapons
from KavachApp.server.config import load_config
from KavachApp.server.shared_frame import update_current_frame

# Load YOLOv8 model
model = YOLO('F:/Pycharm/KavachPrime/runs/detect/train/weights/best.pt')


# --- SETTINGS LOADER (Live from config) ---
def get_user_ai_settings():
    config = load_config()
    users = config.get("users", {})
    if not users:
        return {
            "face_enabled": True,
            "weapon_enabled": True,
            "gesture_enabled": True,
            "posture_enabled": True,
            "face_confidence": 0.6,
            "weapon_confidence": 0.5,
        }

    first_user = next(iter(users.values()))
    thresholds = first_user.get("thresholds", {})

    return {
        "face_enabled": first_user.get("face_enabled", True),
        "weapon_enabled": first_user.get("weapon_enabled", True),
        "gesture_enabled": first_user.get("gesture_enabled", True),  # optional
        "posture_enabled": first_user.get("posture_enabled", True),  # optional
        "face_confidence": thresholds.get("face_confidence", 0.6),
        "weapon_confidence": thresholds.get("weapon_threshold", 0.5),
    }


def detect_connected_cameras(max_tested=10):
    camera_dict = {}
    for index in range(max_tested):
        cap = cv2.VideoCapture(index)
        if cap.isOpened():
            cam_name = f"CAM_{index}"
            camera_dict[cam_name] = index
            cap.release()
    return camera_dict


def send_frame_to_flask(camera_id, frame):
    update_current_frame(camera_id, frame)


# --- MAIN CAMERA THREAD ---
def process_camera(camera_id, source):
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        push_alert(camera_id, f"Failed to open camera feed: {source}", severity="HIGH")
        return

    print(f"[INFO] Started processing for {camera_id}")

    out = None
    is_recording = False
    record_start_time = None

    while True:
        ret, frame = cap.read()
        if not ret:
            push_alert(camera_id, "Camera feed lost", severity="HIGH")
            break

        frame = cv2.resize(frame, (640, 640))
        ai_settings = get_user_ai_settings()
        model.conf = ai_settings["weapon_confidence"]

        # Load recording settings
        config = load_config()
        user_config = next(iter(config.get("users", {}).values()), {})
        save_dir = user_config.get("recording_path", "recordings")
        duration = user_config.get("recording_duration", 20)  # hardcoded to 20 seconds per your request
        os.makedirs(save_dir, exist_ok=True)

        # --- Face Recognition ---
        is_known = False
        if ai_settings["face_enabled"]:
            frame, is_known = recognize_faces(
                frame,
                "F:/Pycharm/KavachPrime/EncodeFile_Detailed.p",
                camera_id=camera_id,
                threshold=ai_settings["face_confidence"]
            )

        # --- Weapon Detection ---
        if ai_settings["weapon_enabled"]:
            frame, _ = detect_weapons(frame, model)

        # --- Posture Detection ---
        if ai_settings.get("posture_enabled", True):
            frame = detect_posture(frame, camera_id)

        # --- Suspicion Timer ---
        update_suspicion_timer(is_known_person=is_known, camera_id=camera_id)

        # --- Stream to Web Preview ---
        send_frame_to_flask(camera_id, frame)

        # --- Recording Logic ---
        if not is_known:
            if not is_recording:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = os.path.join(save_dir, f"{camera_id}_{timestamp}.avi")
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
                out = cv2.VideoWriter(filename, fourcc, 20.0, (640, 640))
                is_recording = True
                record_start_time = time.time()
                print(f"[REC] Started recording: {filename}")
            if out:
                out.write(frame)

            # Stop after 20 seconds
            if time.time() - record_start_time >= duration:
                print(f"[REC] Stopped recording after {duration}s: {camera_id}")
                out.release()
                out = None
                is_recording = False

        else:
            if is_recording:
                # Stop recording early because known person appeared
                print(f"[REC] Stopped recording (interrupted by known person): {camera_id}")
                out.release()
                out = None
                is_recording = False

    # Cleanup
    if is_recording and out:
        out.release()
    cap.release()
    print(f"[INFO] Camera {camera_id} feed closed.")

# --- LAUNCH THREADS ---
def start_all_cameras():
    camera_sources = detect_connected_cameras()
    if not camera_sources:
        print("[ERROR] No camera devices found.")
        return

    print(f"[INFO] Detected Cameras: {list(camera_sources.keys())}")

    threads = []
    for cam_id, source in camera_sources.items():
        t = threading.Thread(target=process_camera, args=(cam_id, source))
        t.start()
        threads.append(t)
        time.sleep(1)

    for t in threads:
        t.join()


if __name__ == "__main__":
    start_all_cameras()
