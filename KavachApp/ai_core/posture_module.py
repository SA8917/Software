import cv2
import time
import mediapipe as mp
from KavachApp.ai_core.alert_bus import push_alert
from KavachApp.ai_core.settings import settings

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(min_detection_confidence=0.5,
                    min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

# State dictionary to store posture timing
posture_state = {}  # {camera_id: {"start": timestamp, "status": "normal"/"crouching"}}

def detect_posture(frame, camera_id="CAM_1"):
    global posture_state

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(frame_rgb)

    height, width = frame.shape[:2]
    suspicious = False

    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark

        left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
        left_knee = landmarks[mp_pose.PoseLandmark.LEFT_KNEE]
        right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE]

        hip_y = (left_hip.y + right_hip.y) / 2
        knee_y = (left_knee.y + right_knee.y) / 2

        # Convert to pixel values
        hip_y_pixel = int(hip_y * height)
        knee_y_pixel = int(knee_y * height)

        # Heuristic: crouching if hip is close to knee
        if abs(knee_y_pixel - hip_y_pixel) < 80:
            suspicious = True

            if camera_id not in posture_state or posture_state[camera_id]["status"] == "normal":
                posture_state[camera_id] = {"start": time.time(), "status": "crouching"}
            else:
                elapsed = time.time() - posture_state[camera_id]["start"]
                if elapsed > settings["crouch_time_threshold"]:
                    push_alert(camera_id, f"Suspicious crouching > {elapsed:.1f}s", severity="HIGH")
                    posture_state[camera_id]["start"] = time.time()

            # Draw red bounding box around person
            left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]

            x1 = int(min(left_shoulder.x, right_shoulder.x) * width) - 20
            y1 = int(min(left_shoulder.y, right_shoulder.y) * height) - 20
            x2 = int(max(left_knee.x, right_knee.x) * width) + 20
            y2 = int(max(left_knee.y, right_knee.y) * height) + 20

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(frame, "Crouching Detected", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        else:
            if camera_id not in posture_state or posture_state[camera_id]["status"] == "crouching":
                posture_state[camera_id] = {"start": time.time(), "status": "normal"}

            cv2.putText(frame, "Normal Posture", (30, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    return frame
