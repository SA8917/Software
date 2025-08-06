# ai_core/gesture_module.py

import cv2
import mediapipe as mp
from KavachApp.ai_core.alert_bus import push_alert
gesture_enabled = True
mp_hands = mp.solutions.hands
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

hands = None
pose = None

def init_gesture_module():
    global hands, pose
    hands = mp_hands.Hands(static_image_mode=False,
                           max_num_hands=2,
                           min_detection_confidence=0.5,
                           min_tracking_confidence=0.5)
    pose = mp_pose.Pose(min_detection_confidence=0.5,
                        min_tracking_confidence=0.5)
    print("[INIT] Gesture module initialized")

def run_gesture_detection(frame, camera_id="CAM_1"):
    global hands, pose
    if not gesture_enabled or hands is None or pose is None:
        return frame

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    hand_results = hands.process(frame_rgb)
    pose_results = pose.process(frame_rgb)

    # HAND GESTURE: Pinch
    if hand_results.multi_hand_landmarks:
        for hand_landmarks in hand_results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            dist = ((thumb_tip.x - index_tip.x) ** 2 + (thumb_tip.y - index_tip.y) ** 2) ** 0.5

            if dist < 0.05:
                cv2.putText(frame, "Pinch Gesture", (30, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
                push_alert(camera_id, "Suspicious gesture detected: Pinch", severity="MEDIUM")

    # POSE GESTURE: Hand Raised
    if pose_results.pose_landmarks:
        mp_drawing.draw_landmarks(frame, pose_results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        left_wrist = pose_results.pose_landmarks.landmark[mp_pose.PoseLandmark.LEFT_WRIST]
        left_shoulder = pose_results.pose_landmarks.landmark[mp_pose.PoseLandmark.LEFT_SHOULDER]

        if left_wrist.y < left_shoulder.y:
            cv2.putText(frame, "Hand Raised", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            push_alert(camera_id, "Hand raised gesture detected", severity="INFO")

    return frame
