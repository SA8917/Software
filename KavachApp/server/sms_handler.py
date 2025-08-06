import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import random
from datetime import datetime, timedelta
import json
import os

# Replace these with your actual Gmail and App Password
SENDER_EMAIL = "kavachsecure.cop@gmail.com"
APP_PASSWORD = "wkuoudidlanvyzqo"  # App password from Google, not your Gmail password

CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'user_config.json')


def load_config():
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)

def save_config(config):
    with open(CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=4)

def send_otp_email(recipient_email: str, username: str) -> bool:
    otp = str(random.randint(100000, 999999))
    expiry_time = (datetime.now() + timedelta(minutes=5)).isoformat()

    config = load_config()
    if username not in config.get("users", {}):
        print("User not found in config")
        return False

    config["users"][username]["otp"] = otp
    config["users"][username]["otp_expiry"] = expiry_time
    save_config(config)

    subject = "Kavach Security: OTP for Password Reset"
    body = f"""
    Hello,

    Your One-Time Password (OTP) for resetting your Kavach account password is:

        {otp}

    This OTP is valid for 5 minutes. Please do not share it with anyone.

    Regards,  
    Kavach AI Surveillance Team
    """

    # Compose the email
    message = MIMEMultipart()
    message['From'] = SENDER_EMAIL
    message['To'] = recipient_email
    message['Subject'] = subject
    message.attach(MIMEText(body, 'plain'))

    try:
        # Send the email via Gmail's SMTP server
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(message)
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send OTP Email: {e}")
        return False

def verify_otp(username: str, input_otp: str):
    config = load_config()
    user = config.get("users", {}).get(username)

    if not user:
        return False, "User not found"

    stored_otp = user.get("otp")
    expiry_str = user.get("otp_expiry")

    if not stored_otp or not expiry_str:
        return False, "No OTP found"

    if datetime.now() > datetime.fromisoformat(expiry_str):
        user["otp"] = ""
        user["otp_expiry"] = ""
        save_config(config)
        return False, "Your OTP has expired. Please request a new one."

    if input_otp != stored_otp:
        return False, "The OTP you have entered is incorrect."

    # Valid OTP
    user["otp"] = ""
    user["otp_expiry"] = ""
    save_config(config)
    return True, "OTP verified successfully."
