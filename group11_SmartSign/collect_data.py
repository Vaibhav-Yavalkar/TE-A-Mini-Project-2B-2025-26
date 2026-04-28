import cv2
import mediapipe as mp
import numpy as np
import os

label = input("Enter gesture name: ")

save_path = f"dataset/{label}"
os.makedirs(save_path, exist_ok=True)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()

cap = cv2.VideoCapture(0)

count = 0

print("Press 's' to save sample, ESC to exit")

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
                cv2.putText(frame, f"Samples: {count}", (10,30),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

                key = cv2.waitKey(1)

                if key == ord('s'):
                    np.save(f"{save_path}/{count}.npy", data)
                    count += 1
                    print(f"Saved {count}")

    cv2.imshow("Collect Data", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()