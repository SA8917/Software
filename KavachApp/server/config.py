import os
import json
import bcrypt

CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'user_config.json')

# -------------------- CONFIG I/O --------------------

def save_config(config):
    with open(CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=4)

def load_config():
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"Config file not found at: {CONFIG_PATH}")

    with open(CONFIG_PATH, 'r') as f:
        config = json.load(f)

    # Initialize missing global defaults
    defaults = {
        "is_locked": False,
        "streaming_enabled": True,
        "camera_streams": {},
        "users": {},
        "recording_path": "recordings/",  # Default path
        "recording_duration": 60          # Default duration in seconds
    }

    updated = False
    for key, val in defaults.items():
        if key not in config:
            config[key] = val
            updated = True

    # Ensure each user has essential fields
    for username, user_data in config.get("users", {}).items():
        if "otp" not in user_data:
            user_data["otp"] = ""
            updated = True
        if "otp_expiry" not in user_data:
            user_data["otp_expiry"] = ""
            updated = True
        if "reset_attempts" not in user_data:
            user_data["reset_attempts"] = {"date": "", "count": 0}
            updated = True
        if "thresholds" not in user_data:
            user_data["thresholds"] = {
                "face_confidence": 0.5,
                "weapon_confidence": 0.5,
                "suspicion_time": 40
            }
            updated = True

    if updated:
        save_config(config)

    return config

# -------------------- PASSWORD METHODS --------------------

def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return hashed.decode()

def verify_password(input_password: str, stored_hash: str) -> bool:
    try:
        return bcrypt.checkpw(input_password.encode(), stored_hash.encode())
    except Exception:
        return False

# -------------------- SYSTEM LOCK METHODS --------------------

def is_system_locked():
    return load_config().get("is_locked", False)

# -------------------- STREAMING SETTINGS --------------------

def is_streaming_enabled():
    return load_config().get("streaming_enabled", True)

def toggle_streaming(enable: bool):
    config = load_config()
    config["streaming_enabled"] = enable
    save_config(config)

def is_camera_streaming(camera_id: str) -> bool:
    return load_config().get("camera_streams", {}).get(camera_id, True)

def set_camera_streaming(camera_id: str, enable: bool):
    config = load_config()
    if "camera_streams" not in config:
        config["camera_streams"] = {}
    config["camera_streams"][camera_id] = enable
    save_config(config)

# -------------------- USER THRESHOLD GET/SET --------------------

def get_user_threshold(username: str, key: str):
    config = load_config()
    return config.get("users", {}).get(username, {}).get("thresholds", {}).get(key)

def set_user_threshold(username: str, key: str, value):
    config = load_config()
    if "users" not in config:
        config["users"] = {}
    if username not in config["users"]:
        config["users"][username] = {}
    if "thresholds" not in config["users"][username]:
        config["users"][username]["thresholds"] = {}

    config["users"][username]["thresholds"][key] = value
    save_config(config)

def is_ai_module_enabled(username: str, module: str) -> bool:
    config = load_config()
    return config.get("users", {}).get(username, {}).get("ai_enabled", {}).get(module, True)

# -------------------- RECORDING SETTINGS --------------------

def get_recording_path() -> str:
    return load_config().get("recording_path", "recordings/")

def set_recording_path(path: str):
    config = load_config()
    config["recording_path"] = path
    save_config(config)

def get_recording_duration() -> int:
    return load_config().get("recording_duration", 60)

def set_recording_duration(duration: int):
    config = load_config()
    config["recording_duration"] = duration
    save_config(config)
