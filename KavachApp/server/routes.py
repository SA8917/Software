import bcrypt
import re
from flask import Blueprint, request, jsonify, Response
from KavachApp.ai_core.settings import load_user_config
from KavachApp.server.sms_handler import send_otp_email
from datetime import datetime, timedelta
import random
from KavachApp.server.config import load_config, save_config


routes = Blueprint('routes', __name__)
camera_bp = Blueprint('camera_bp', __name__)

EMAIL_REGEX = r"^[\w\.-]+@[\w\.-]+\.\w+$"

# ========== AUTH ROUTES ==========

@routes.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")

    if not username or not password or not email:
        return jsonify({"success": False, "message": "All fields are required."}), 400

    if not re.match(EMAIL_REGEX, email):
        return jsonify({"success": False, "message": "Invalid email format."}), 400

    config = load_config()

    if config.get("users", {}).get(username):
        return jsonify({"success": False, "message": "Username already exists."}), 400

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    if "users" not in config:
        config["users"] = {}

    config["users"][username] = {
        "password_hash": hashed,
        "email": email,
        "otp": "",
        "otp_expiry": "",
        "reset_attempts": {
            "date": "",
            "count": 0
        }
    }

    save_config(config)
    return jsonify({"success": True, "message": "User created successfully."}), 200


@routes.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get("username")
    input_password = data.get("password")

    config = load_config()
    users = config.get("users", {})

    if username not in users:
        return jsonify({"success": False, "message": "User not found"}), 404

    stored_hash = users[username].get("password_hash", "")
    try:
        if bcrypt.checkpw(input_password.encode(), stored_hash.encode()):
            return jsonify({"success": True, "message": "Login successful"}), 200
        else:
            return jsonify({"success": False, "message": "Incorrect password"}), 401
    except Exception as e:
        return jsonify({"success": False, "message": f"Password check failed: {e}"}), 500

# ========== OTP VIA EMAIL FOR RESET ==========

@routes.route('/api/request-otp', methods=['POST'])
def request_otp():
    data = request.get_json()
    email = data.get("email")

    config = load_config()
    user = None
    username = None
    for uname, udata in config.get("users", {}).items():
        if udata.get("email") == email:
            user = udata
            username = uname
            break

    if not user:
        return jsonify({"success": False, "message": "Email not found."}), 404

    today = datetime.now().date().isoformat()
    reset_data = user.get("reset_attempts", {"date": today, "count": 0})

    if reset_data["date"] != today:
        reset_data = {"date": today, "count": 0}

    if reset_data["count"] >= 3:
        return jsonify({"success": False, "message": "You have exceeded the OTP request limit for today."}), 429

    otp = str(random.randint(100000, 999999))
    expiry_time = (datetime.now() + timedelta(minutes=5)).isoformat()

    user["otp"] = otp
    user["otp_expiry"] = expiry_time
    reset_data["count"] += 1
    user["reset_attempts"] = reset_data

    save_config(config)

    if send_otp_email(email, otp):
        return jsonify({"success": True, "message": "OTP sent to your registered email.", "username": username}), 200
    else:
        return jsonify({"success": False, "message": "Failed to send OTP. Try again later."}), 500


@routes.route('/api/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()
    email = data.get("email")
    otp = data.get("otp")
    new_password = data.get("new_password")

    config = load_config()
    user = None
    username = None
    for uname, udata in config.get("users", {}).items():
        if udata.get("email") == email:
            user = udata
            username = uname
            break

    if not user:
        return jsonify({"success": False, "message": "Email not found."}), 404

    stored_otp = user.get("otp", "")
    expiry_str = user.get("otp_expiry", "")

    if not stored_otp or not expiry_str:
        return jsonify({"success": False, "message": "No OTP request found. Please request a new one."}), 400

    if datetime.now() > datetime.fromisoformat(expiry_str):
        user["otp"] = ""
        user["otp_expiry"] = ""
        save_config(config)
        return jsonify({"success": False, "message": "Your OTP has expired. Please generate a new one."}), 410

    if otp != stored_otp:
        return jsonify({"success": False, "message": "The OTP you have entered is incorrect."}), 401

    # OTP is valid
    hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
    user["password_hash"] = hashed
    user["otp"] = ""
    user["otp_expiry"] = ""

    save_config(config)
    return jsonify({"success": True, "message": "Password reset successful."}), 200

@routes.route('/api/verify-otp', methods=['POST'])
def verify_otp():
    data = request.get_json()
    email = data.get("email")
    input_otp = data.get("otp")

    config = load_config()
    user = None
    for udata in config.get("users", {}).values():
        if udata.get("email") == email:
            user = udata
            break

    if not user:
        return jsonify({"success": False, "message": "Email not found."}), 404

    stored_otp = user.get("otp", "")
    expiry_str = user.get("otp_expiry", "")

    if not stored_otp or not expiry_str:
        return jsonify({"success": False, "message": "No OTP found. Please request a new one."}), 400

    if datetime.now() > datetime.fromisoformat(expiry_str):
        user["otp"] = ""
        user["otp_expiry"] = ""
        save_config(config)
        return jsonify({"success": False, "message": "Your OTP has expired. Please generate a new one."}), 410

    if input_otp != stored_otp:
        return jsonify({"success": False, "message": "The OTP you have entered is incorrect."}), 401

    return jsonify({"success": True, "message": "OTP verified successfully."}), 200


from KavachApp.server.config import set_user_threshold, get_user_threshold

@routes.route('/api/set-threshold', methods=['POST'])
def set_threshold():
    data = request.get_json()
    username = data.get("username")
    key = data.get("key")  # e.g., "face_confidence"
    value = data.get("value")  # e.g., 0.68

    if not all([username, key, value is not None]):
        return jsonify({"success": False, "message": "Username, key, and value required."}), 400

    try:
        value = float(value)
        if not (0.0 <= value <= 1.0):
            return jsonify({"success": False, "message": "Value must be between 0 and 1."}), 400
        set_user_threshold(username, key, value)
        return jsonify({"success": True, "message": f"{key} updated to {value} for {username}"}), 200
    except Exception as e:
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

@routes.route('/api/get-threshold', methods=['GET'])
def get_threshold():
    username = request.args.get("username")
    key = request.args.get("key")

    if not username or not key:
        return jsonify({"success": False, "message": "Username and key required."}), 400

    value = get_user_threshold(username, key)
    if value is None:
        return jsonify({"success": False, "message": "Threshold not found"}), 404

    return jsonify({"success": True, "value": value}), 200

@routes.route('/api/set-toggle', methods=['POST'])
def set_toggle():
    data = request.get_json()
    key = data.get("key")
    value = data.get("value")

    if not key:
        return jsonify({"success": False, "message": "Missing key"}), 400

    config = load_user_config()
    config[key] = value
    save_config(config)

    return jsonify({"success": True, "message": f"{key} set to {value}"}), 200
@routes.route('/api/get-toggle', methods=['GET'])
def get_toggle():
    key = request.args.get("key")
    if not key:
        return jsonify({"success": False, "message": "Key required"}), 400

    config = load_config()
    value = config.get(key)
    if value is None:
        return jsonify({"success": False, "message": "Toggle not found"}), 404

    return jsonify({"success": True, "value": value}), 200
@routes.route('/api/set-recording-path', methods=['POST'])
def set_recording_path():
    data = request.json
    path = data.get("path")
    username = data.get("username")

    if not path or not isinstance(path, str):
        return jsonify({"success": False, "message": "Invalid path."}), 400

    config = load_config()
    if "users" not in config or username not in config["users"]:
        return jsonify({"success": False, "message": "User not found."}), 404

    config["users"][username]["recording_path"] = path
    save_config(config)

    return jsonify({"success": True, "message": "Recording path updated."}), 200


@routes.route('/api/set-recording-duration', methods=['POST'])
def set_recording_duration():
    data = request.json
    duration = data.get("duration")
    username = data.get("username")

    try:
        duration = int(duration)
        if duration < 3 or duration > 60:
            raise ValueError()
    except Exception:
        return jsonify({"success": False, "message": "Invalid duration. Must be between 3 and 60 seconds."}), 400

    config = load_config()
    if "users" not in config or username not in config["users"]:
        return jsonify({"success": False, "message": "User not found."}), 404

    config["users"][username]["recording_duration"] = duration
    save_config(config)

    return jsonify({"success": True, "message": "Recording duration updated."}), 200
