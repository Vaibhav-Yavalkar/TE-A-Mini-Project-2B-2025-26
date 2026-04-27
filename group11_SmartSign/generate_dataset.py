import os
import numpy as np

labels = [
    "hello","yes","no","thank_you","help",
    "please","sorry","eat","drink","stop"
]

os.makedirs("dataset", exist_ok=True)

for i, label in enumerate(labels):
    folder = f"dataset/{label}"
    os.makedirs(folder, exist_ok=True)

    for j in range(5):  # 5 samples per class
        data = np.random.rand(63)

        # Add pattern so model can learn difference
        data += i * 0.1

        np.save(f"{folder}/{j}.npy", data)

print("✅ Dataset created (10 classes, 5 samples each)")