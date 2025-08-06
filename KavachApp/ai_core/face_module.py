# KavachApp/ai_core/face_module.py

import pickle
import numpy as np
import cv2
from insightface.app import FaceAnalysis
from sklearn.metrics.pairwise import cosine_similarity
from KavachApp.ai_core.suspicious_behavior import suspicion_tracker

face_app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'])
face_app.prepare(ctx_id=0)

# Load embeddings only once globally (better performance)
_cached_encodings = None
def load_known_embeddings_cosine(path):
    global _cached_encodings
    if _cached_encodings is not None:
        return _cached_encodings

    try:
        with open(path, 'rb') as f:
            detailed_data = pickle.load(f)
    except Exception as e:
        print(f"[ERROR] Failed to load embeddings: {e}")
        return []

    known_encodings = []
    for name, data in detailed_data.items():
        try:
            embeddings = np.array(data["embeddings"])
            if embeddings.size == 0:
                continue
            avg_embedding = np.mean(embeddings, axis=0)
            known_encodings.append((avg_embedding.reshape(1, -1), name))
        except Exception as e:
            print(f"[WARN] Skipping {name}: {e}")
            continue

    _cached_encodings = known_encodings
    print(f"[INFO] Loaded {len(known_encodings)} face identities.")
    return known_encodings

def recognize_faces(frame, embedding_path, camera_id="CAM_1", threshold=0.60):
    encode_list_known = load_known_embeddings_cosine(embedding_path)
    faces = face_app.get(frame)
    is_known = False

    for face in faces:
        emb = np.array(face.embedding).reshape(1, -1)
        name = "Unknown"
        color = (0, 0, 255)

        for db_emb, db_name in encode_list_known:
            similarity = cosine_similarity(emb, db_emb)[0][0]
            if similarity > threshold:
                name = db_name
                color = (0, 255, 0)
                is_known = True
                break

        # ✅ If suspicious timer is active, override label +color
        if not is_known and suspicion_tracker.get(camera_id, {}).get("active", False):
            name = "Suspicious"
            color = (128, 0, 128)  # Purple

        # Draw
        x1, y1, x2, y2 = map(int, face.bbox)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, name.upper(), (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    return frame, is_known

