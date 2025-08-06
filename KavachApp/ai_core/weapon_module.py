import cv2
import torch
import numpy as np
from ultralytics import YOLO
from KavachApp.ai_core.alert_bus import push_alert
from KavachApp.ai_core.settings import settings

# Device selection
device = 'cuda' if torch.cuda.is_available() else 'cpu'

# Load model
model = YOLO('F:/Pycharm/KavachPrime/runs/detect/train/weights/best.pt')
model.to(device)
model.conf = settings.get("weapon_confidence_threshold", 0.6)

WEAPON_CLASSES = ['gun', 'rifle']  # Customize based on your training classes

def detect_weapons(frame, camera_id="CAM_1"):
    has_weapon = False
    threshold = settings.get("weapon_confidence_threshold", 0.6)

    try:
        results = model(frame, verbose=False)
        if isinstance(results, list):
            results = results[0]

        if not hasattr(results, 'boxes') or results.boxes is None:
            return frame, False

        names = results.names  # class_id → label mapping

        for box in results.boxes:
            xyxy = box.xyxy.cpu().numpy().flatten()
            conf = box.conf.cpu().item() if box.conf is not None else 0.0
            cls = int(box.cls.cpu().item()) if box.cls is not None else -1

            if len(xyxy) < 4:
                continue  # malformed box

            x1, y1, x2, y2 = map(int, xyxy[:4])
            label = names[cls] if cls in names else f"class_{cls}"

            if conf >= threshold and label.lower() in WEAPON_CLASSES:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 255), 2)
                cv2.putText(frame, f"{label} ({conf:.2f})", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                push_alert(camera_id, f"Weapon detected: {label} ({conf:.2f})", severity="HIGH")
                has_weapon = True

    except Exception as e:
        print(f"[ERROR] Weapon detection failed: {e}")

    return frame, has_weapon
