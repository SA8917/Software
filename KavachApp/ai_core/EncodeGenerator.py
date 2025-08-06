import cv2
import os
import numpy as np
import pickle
from insightface.app import FaceAnalysis
from collections import defaultdict
from tqdm import tqdm
from typing import BinaryIO

# Initialize FaceAnalysis
app = FaceAnalysis(name='buffalo_l', providers=['CUDAExecutionProvider'])
app.prepare(ctx_id=0)

video_folder = "Images/Family Members"
all_embeddings = defaultdict(list)
frame_info_log = defaultdict(list)


def process_videos_for_embeddings(video_dir: str, sampling_rate: int = 1, max_frames_per_person: float = float('inf')) -> None:
    for file in tqdm(os.listdir(video_dir), desc="Processing Videos"):
        if file.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
            video_path = os.path.join(video_dir, file)
            person_name = os.path.splitext(file)[0].split("_")[0]

            print(f"\nOpening video: {file} as '{person_name}'")
            cap = cv2.VideoCapture(video_path)

            if not cap.isOpened():
                print(f"Could not open video: {video_path}")
                continue

            frame_count, detected = 0, 0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            print(f"Total frames in video: {total_frames}")

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_count % sampling_rate == 0:
                    try:
                        faces = app.get(frame)
                        if faces:
                            all_embeddings[person_name].append(faces[0].embedding)
                            frame_info_log[person_name].append(frame_count)
                            detected += 1
                            print(f"Face detected in frame {frame_count} ({detected} total)")

                            if detected >= max_frames_per_person:
                                print(f"Stopping early for '{person_name}' after {detected} samples.")
                                break

                    except Exception as e:
                        print(f"Error during face detection: {e}")

                frame_count += 1

            cap.release()


# Run the video processing
process_videos_for_embeddings(video_folder)

# Average embeddings and prepare for saving
encodings, names, per_person_detailed = [], [], {}

for identity, emb_list in all_embeddings.items():
    if emb_list:
        avg_embedding = np.mean(np.array(emb_list, dtype=np.float32), axis=0)
        encodings.append(avg_embedding)
        names.append(identity)
        per_person_detailed[identity] = {
            "embeddings": emb_list,
            "source_frames": frame_info_log[identity]
        }
        print(f"Saved encoding for '{identity}' ({len(emb_list)} samples)")

# Save main encoding file
with open("../../EncodeFile.p", "wb") as f:  # type: BinaryIO
    pickle.dump((encodings, names), f)

# Save detailed embeddings
with open("../../EncodeFile_Detailed.p", "wb") as f:  # type: BinaryIO
    pickle.dump(per_person_detailed, f)

print("\nEncoding files generated: 'EncodeFile.p' (main) and 'EncodeFile_Detailed.p' (full embeddings')")
