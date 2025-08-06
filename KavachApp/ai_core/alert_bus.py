from datetime import datetime
import queue
import time
import smtplib
from email.mime.text import MIMEText
from KavachApp.ai_core.settings import get as get_setting

# Queue for real-time alert delivery
alert_queue = queue.Queue()

# List to store alert logs for GUI display
alert_log = []

# Track cooldown for unknown + weapon alerts
unknown_weapon_cooldown = {}  # camera_id → last_alert_time (float)


def send_email_alert(subject, body):
    recipients = get_setting("alert_contacts")
    if not recipients:
        print("[INFO] No alert email contacts configured.")
        return

    sender_email = "kavachsecure.cop@gmail.com"  # 🔁 Replace this with your Gmail
    sender_password = "wkuoudidlanvyzqo"         # 🔁 Replace with Gmail App Password

    for recipient in recipients:
        try:
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = sender_email
            msg['To'] = recipient

            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, recipient, msg.as_string())
                print(f"[EMAIL] Alert sent to {recipient}")
        except Exception as e:
            print(f"[EMAIL ERROR] Could not send alert to {recipient}: {e}")


def push_alert(camera_id, message, severity="MEDIUM"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    icon = {
        "HIGH": "🚨",
        "MEDIUM": "⚠️",
        "LOW": "🔔"
    }.get(severity.upper(), "🔔")

    styled_message = f"{icon} [{severity.upper()}] {message} | 📷 {camera_id} | 🕒 {timestamp}"

    alert = {
        "camera_id": camera_id,
        "message": styled_message,
        "severity": severity,
        "timestamp": timestamp
    }

    alert_queue.put(alert)
    alert_log.append(alert)
    print(styled_message)

    # Send email notification
    send_email_alert(
        subject=f"Kavach Alert [{severity.upper()}] on {camera_id}",
        body=styled_message
    )


def push_unknown_weapon_alert(camera_id, cooldown=60):
    current_time = time.time()
    last_time = unknown_weapon_cooldown.get(camera_id, 0)
    if current_time - last_time >= cooldown:
        push_alert(camera_id, "Unknown person detected with weapon", severity="HIGH")
        unknown_weapon_cooldown[camera_id] = current_time
    else:
        print(f"[INFO] Weapon alert on {camera_id} suppressed due to cooldown.")


def get_alert_log():
    """Returns a copy of the alert log for GUI display."""
    return alert_log.copy()


def pop_alert():
    """Returns the next alert from the queue (non-blocking)."""
    try:
        return alert_queue.get_nowait()
    except queue.Empty:
        return None
