import cv2
import numpy as np
import pickle
import time
import mediapipe as mp
from ultralytics import YOLO
from insightface.app import FaceAnalysis
from sklearn.metrics.pairwise import cosine_similarity
import warnings

warnings.filterwarnings('ignore')

# Load face recognition model
face_app = FaceAnalysis(name='buffalo_l', providers=['CUDAExecutionProvider'])
face_app.prepare(ctx_id=0)

prev_time = 0

# Load trained weapon detection model
weapon_model = YOLO('runs/detect/train/weights/best.pt')

# Load embeddings
detailed_data = pickle.load(open("EncodeFile_Detailed.p", "rb"))
encodeListKnown = [np.mean(np.array(data["embeddings"]), axis=0) for data in detailed_data.values()]
Auth_members = list(detailed_data.keys())

# Pose and hand detection
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(model_complexity=1)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

# Timers
pose_suspicion_start = None
presence_suspicion_start = None
crouch_delay = 3
scan_delay_seconds = 40
suspicious_flagged_pose = False
suspicious_flagged_presence = False

# Optimized video capture
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

# Match embedding with known list
def match_face(embedding, known_encodings, threshold=0.6):
    if len(known_encodings) == 0:
        return "Unknown"
    similarities = cosine_similarity(embedding.reshape(1, -1), known_encodings)[0]
    best_match_index = np.argmax(similarities)
    return Auth_members[best_match_index] if similarities[best_match_index] > threshold else "Unknown"

# Crouching logic
def is_crouching(landmarks):
    l_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
    r_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
    l_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP.value]
    r_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]
    shoulder_y = (l_shoulder.y + r_shoulder.y) / 2
    hip_y = (l_hip.y + r_hip.y) / 2
    return hip_y - shoulder_y < -0.15

# Gesture classification
def classify_hand_gesture(landmarks):
    thumb_tip = landmarks[4]
    index_tip = landmarks[8]
    middle_tip = landmarks[12]
    ring_tip = landmarks[16]
    pinky_tip = landmarks[20]
    wrist = landmarks[0]

    if (index_tip.y < wrist.y and middle_tip.y < wrist.y and
            ring_tip.y < wrist.y and pinky_tip.y < wrist.y and
            thumb_tip.x < wrist.x):
        return "HELP"
    elif all(abs(tip.y - wrist.y) < 0.05 for tip in [index_tip, middle_tip, ring_tip, pinky_tip]):
        return "HOSTAGE"
    elif (index_tip.y < wrist.y < thumb_tip.y and
          all(tip.y > wrist.y for tip in [middle_tip, ring_tip, pinky_tip])):
        return "CALL 911"
    return None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pose_result = pose.process(image_rgb)
    hand_result = hands.process(image_rgb)

    faces = face_app.get(frame)
    detected_faces = []
    someone_known = False
    unknown_detected = False

    for face in faces:
        x1, y1, x2, y2 = map(int, face.bbox)
        emb = face.embedding
        name = match_face(emb, np.array(encodeListKnown))
        lower_name = name.lower()

        if lower_name.startswith("host"):
            color = (0, 255, 0)
            someone_known = True
        elif lower_name.startswith("member") or lower_name in ["wife", "kid"]:
            color = (255, 255, 0)
            someone_known = True
        elif lower_name == "unknown":
            unknown_detected = True
            color = (0, 0, 255)
            if suspicious_flagged_presence:
                name = "SUSPICIOUS"
        else:
            color = (200, 200, 200)

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, name.upper(), (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        detected_faces.append((lower_name, (x1, y1, x2, y2)))

    if someone_known:
        pose_suspicion_start = None
        presence_suspicion_start = None
        suspicious_flagged_pose = False
        suspicious_flagged_presence = False

    if pose_result.pose_landmarks and not someone_known:
        crouching = is_crouching(pose_result.pose_landmarks.landmark)
        if crouching:
            if pose_suspicion_start is None:
                pose_suspicion_start = time.time()
            elif time.time() - pose_suspicion_start >= crouch_delay and not suspicious_flagged_pose:
                print("🚨 ALERT: Suspicious crouching unknown individual detected!")
                suspicious_flagged_pose = True
        else:
            pose_suspicion_start = None
            suspicious_flagged_pose = False

    if unknown_detected and not someone_known:
        if presence_suspicion_start is None:
            presence_suspicion_start = time.time()
        elif time.time() - presence_suspicion_start >= scan_delay_seconds and not suspicious_flagged_presence:
            print("🚨 ALERT: Unknown person present for over 40 seconds!")
            suspicious_flagged_presence = True
    else:
        presence_suspicion_start = None
        suspicious_flagged_presence = False

    if hand_result.multi_hand_landmarks:
        for hand_landmarks in hand_result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            gesture = classify_hand_gesture(hand_landmarks.landmark)
            if gesture:
                label = gesture.upper()
                for (p_name, _) in detected_faces:
                    if p_name.startswith("host"):
                        if label == "HELP":
                            print("⚠️ HOST asked for HELP!")
                        elif label == "HOSTAGE":
                            print("🚨 HOST is being HELD HOSTAGE!")
                        elif label == "CALL 911":
                            print("📞 HOST wants to CALL 911!")

    results = weapon_model(frame, stream=True)
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            label = weapon_model.names[cls]
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            box_color = (0, 0, 255)
            tag = f"Unknown with {label.upper()}"

            for (person, (fx1, fy1, fx2, fy2)) in detected_faces:
                if fx1 < x1 < fx2 and fy1 < y1 < fy2:
                    if person == "member":
                        box_color, tag = (0, 255, 255), f"Member with {label.upper()}"
                    elif person == "host":
                        box_color, tag = (0, 255, 0), f"Host with {label.upper()}"
                    elif person == "member":
                        box_color, tag = (255, 0, 0), f"Kid with {label.upper()}"
                    elif person == "suspicious":
                        tag = f"SUSPICIOUS with {label.upper()}"

            cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
            cv2.putText(frame, tag, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, box_color, 2)

    curr_time = time.time()
    fps = 1 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0
    prev_time = curr_time

    cv2.putText(frame, f"FPS: {int(fps)}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    bg = cv2.imread("Resources/Kavach_final.jpg")
    preview = cv2.resize(frame, (1100, 558))
    bg[180:180 + 558, 150:150 + 1100] = preview
    cv2.imshow("Kavach", bg)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
