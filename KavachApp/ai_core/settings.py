# ai_core/settings.py

import json
import os

# Default thresholds and toggles
DEFAULT_SETTINGS = {
    "face_detection": True,
    "weapon_detection": True,
    "gesture_detection": True,
    "posture_detection": True,

    "face_similarity_threshold": 0.6,
    "weapon_confidence_threshold": 0.6,
    "crouch_time_threshold": 40,
    "unknown_presence_threshold": 20,

    "camera_count": 1,
    "known_faces": [],
    "alert_contacts": [],
}

CONFIG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'user_config.json'))

def load_user_config():
    try:
        with open(CONFIG_PATH, 'r') as f:
            user_config = json.load(f)
            return user_config
    except Exception as e:
        print(f"[WARNING] Could not load user_config.json: {e}")
        return {}

# Merge default settings with user config
user_config = load_user_config()
settings = {**DEFAULT_SETTINGS, **{
    "weapon_confidence_threshold": user_config.get("weapon_threshold", DEFAULT_SETTINGS["weapon_confidence_threshold"]),
    "gesture_detection": user_config.get("gesture_toggle", DEFAULT_SETTINGS["gesture_detection"]),
    "unknown_presence_threshold": user_config.get("unknown_presence_threshold", DEFAULT_SETTINGS["unknown_presence_threshold"]),
    "crouch_time_threshold": user_config.get("crouch_time_threshold", DEFAULT_SETTINGS["crouch_time_threshold"]),
    "known_faces": user_config.get("known_faces", []),
    "alert_contacts": user_config.get("alert_contacts", []),
}}
# Accessor helpers
def get(key):
    return settings.get(key)

def set(key, value):
    settings[key] = value

def all():
    return settings
