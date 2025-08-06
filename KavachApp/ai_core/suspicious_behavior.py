import time
from KavachApp.ai_core.alert_bus import push_alert, push_unknown_weapon_alert
from KavachApp.ai_core.settings import settings

# Track unknown presence per camera for suspicion detection
suspicion_tracker = {}  # camera_id → {start: float, active: bool}

# Track cooldown timer for general unknown notifications
unknown_notify_tracker = {}  # camera_id → last_alert_time (float)

def update_suspicion_timer(is_known_person, camera_id="CAM_1", weapon_detected=False):
    current_time = time.time()
    threshold = settings.get("unknown_presence_threshold", 20)
    cooldown = 60  # seconds for unknown presence notification

    # Handle known person
    if is_known_person:
        if camera_id in suspicion_tracker:
            print(f"[INFO] Known person detected on {camera_id}. Resetting suspicion timer.")
            del suspicion_tracker[camera_id]
        if camera_id in unknown_notify_tracker:
            del unknown_notify_tracker[camera_id]
        return

    # --- NEW: Unknown + Weapon Detection (with cooldown) ---
    if weapon_detected:
        push_unknown_weapon_alert(camera_id)

    # Basic unknown detection (medium alert)
    last_alert_time = unknown_notify_tracker.get(camera_id)
    if not last_alert_time or (current_time - last_alert_time) >= cooldown:
        push_alert(camera_id, "Unknown person detected", severity="MEDIUM")
        unknown_notify_tracker[camera_id] = current_time

    # Suspicious behavior tracking (long unknown presence)
    if camera_id not in suspicion_tracker:
        suspicion_tracker[camera_id] = {"start": current_time, "active": False}
        print(f"[DEBUG] Started suspicion timer for {camera_id}")

    elapsed = current_time - suspicion_tracker[camera_id]["start"]
    print(f"[DEBUG] Unknown person on {camera_id} for {elapsed:.1f}s")

    if elapsed >= threshold and not suspicion_tracker[camera_id]["active"]:
        print(f"[ALERT] Suspicious unknown activity on {camera_id} for {int(elapsed)}s")
        push_alert(camera_id, f"Unknown person visible for {int(elapsed)} seconds", severity="HIGH")
        suspicion_tracker[camera_id]["active"] = True
