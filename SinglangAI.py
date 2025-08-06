import cv2
import os
import numpy as np
import mediapipe as mp


mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1)
DATA_DIR = "gesture_dataset"
OUTPUT_DIR = "gesture_skeleton_data"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def extract_keypoints_from_video(video_path):
    cap = cv2.VideoCapture(video_path)
    keypoints_sequence = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(frame_rgb)

        if result.multi_hand_landmarks:
            landmarks = result.multi_hand_landmarks[0].landmark
            keypoints = np.array([[lm.x, lm.y, lm.z] for lm in landmarks]).flatten()
            keypoints_sequence.append(keypoints)

    cap.release()
    return np.array(keypoints_sequence)

# Loop through gesture folders and process videos
for gesture_label in os.listdir(DATA_DIR):
    gesture_path = os.path.join(DATA_DIR, gesture_label)
    output_gesture_dir = os.path.join(OUTPUT_DIR, gesture_label)
    os.makedirs(output_gesture_dir, exist_ok=True)

    for file in os.listdir(gesture_path):
        if file.endswith(".mp4"):
            input_path = os.path.join(gesture_path, file)
            output_path = os.path.join(output_gesture_dir, file.replace(".mp4", ".npy"))
            sequence = extract_keypoints_from_video(input_path)
            np.save(output_path, sequence)
