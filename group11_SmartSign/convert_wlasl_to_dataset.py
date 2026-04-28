import cv2
import mediapipe as mp
import numpy as np
import os

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()

video_folder = "videos"
output_folder = "dataset"

selected_classes = [
    "hello","thanks","yes","no","help",
    "eat","drink","stop","go","please"
]

os.makedirs(output_folder, exist_ok=True)

for video_file in os.listdir(video_folder):
    label = video_file.split('_')[0]

    if label not in selected_classes:
        continue

    cap = cv2.VideoCapture(os.path.join(video_folder, video_file))

    count = 0
    save_path = os.path.join(output_folder, label)
    os.makedirs(save_path, exist_ok=True)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(img)

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                data = []
                for lm in hand_landmarks.landmark:
                    data.extend([lm.x, lm.y, lm.z])

                if len(data) == 63:
                    np.save(f"{save_path}/{count}.npy", data)
                    count += 1

    cap.release()

print("✅ Dataset ready from WLASL")