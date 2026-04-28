#!/usr/bin/env python3
"""
Professional Hand Gesture Data Collection Tool
Collects training data for hand sign recognition model
"""

import cv2
import mediapipe as mp
import numpy as np
import os
import sys
from pathlib import Path
import json
from datetime import datetime

class GestureDataCollector:
    def __init__(self, dataset_path="dataset"):
        self.dataset_path = Path(dataset_path)
        self.dataset_path.mkdir(exist_ok=True)
        
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        self.mp_drawing = mp.solutions.drawing_utils
        self.cap = None
        self.stats = {}
        
    def print_banner(self):
        """Print welcome banner"""
        print("\n" + "="*60)
        print("  SMARTY Hand Gesture Data Collection Tool")
        print("="*60)
        print("\n📊 Gesture Data Collection Interface")
        print("-" * 60)
        
    def show_instructions(self):
        """Show usage instructions"""
        print("\n📖 INSTRUCTIONS:")
        print("-" * 60)
        print("1. Choose to collect NEW gesture or ADD to existing")
        print("2. Position your hand clearly in the camera")
        print("3. Press 's' to capture a sample")
        print("4. Aim for 20-30 samples per gesture")
        print("5. Vary hand position, angle, and distance")
        print("6. Press 'ESC' when done with the gesture")
        print("\n💡 TIPS:")
        print("   - Good lighting is essential")
        print("   - Show full hand in frame")
        print("   - Capture from different angles")
        print("   - Include different hand positions")
        print("-" * 60)
        
    def list_existing_gestures(self):
        """List all existing gesture datasets"""
        gestures = [d for d in self.dataset_path.iterdir() if d.is_dir()]
        if not gestures:
            print("\n📁 No existing gestures found.")
            return None
        
        print("\n📁 EXISTING GESTURES:")
        for i, gesture_dir in enumerate(sorted(gestures), 1):
            samples = len(list(gesture_dir.glob("*.npy")))
            print(f"  {i}. {gesture_dir.name}: {samples} samples")
        return sorted(gestures)
        
    def get_gesture_input(self):
        """Get gesture name from user"""
        print("\n🎯 SELECT GESTURE:")
        print("-" * 60)
        
        existing = self.list_existing_gestures()
        
        print("\nOptions:")
        print("  1. Create NEW gesture")
        if existing:
            print("  2. Add to EXISTING gesture")
        print("  3. View statistics")
        print("  4. Delete gesture")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            return self.create_new_gesture()
        elif choice == "2" and existing:
            return self.add_to_existing_gesture(existing)
        elif choice == "3":
            return self.view_statistics()
        elif choice == "4" and existing:
            return self.delete_gesture(existing)
        else:
            print("❌ Invalid choice!")
            return None
            
    def create_new_gesture(self):
        """Create a new gesture"""
        gesture_name = input("\n📝 Enter gesture name (e.g., 'hello', 'stop'): ").strip().lower()
        
        if not gesture_name:
            print("❌ Gesture name cannot be empty!")
            return None
            
        if not gesture_name.isalnum() or "_" not in gesture_name and " " not in gesture_name:
            gesture_name = gesture_name.replace(" ", "_")
        
        gesture_path = self.dataset_path / gesture_name
        if gesture_path.exists():
            response = input(f"⚠️  '{gesture_name}' already exists. Overwrite? (y/n): ").strip().lower()
            if response != 'y':
                print("Cancelled.")
                return None
            import shutil
            shutil.rmtree(gesture_path)
        
        gesture_path.mkdir(exist_ok=True)
        print(f"\n✅ Created gesture: {gesture_name}")
        return gesture_name
        
    def add_to_existing_gesture(self, existing):
        """Add samples to existing gesture"""
        idx = int(input("\nEnter gesture number: ")) - 1
        if 0 <= idx < len(existing):
            return existing[idx].name
        print("❌ Invalid choice!")
        return None
        
    def view_statistics(self):
        """View dataset statistics"""
        print("\n📊 DATASET STATISTICS:")
        print("-" * 60)
        
        gestures = [d for d in self.dataset_path.iterdir() if d.is_dir()]
        if not gestures:
            print("No data collected yet.")
            return None
        
        total_samples = 0
        for gesture_dir in sorted(gestures):
            samples = len(list(gesture_dir.glob("*.npy")))
            print(f"  {gesture_dir.name}: {samples} samples")
            total_samples += samples
        
        print(f"\n  TOTAL: {total_samples} samples across {len(gestures)} gestures")
        print("-" * 60)
        return None
        
    def delete_gesture(self, existing):
        """Delete a gesture dataset"""
        idx = int(input("\nEnter gesture number to delete: ")) - 1
        if 0 <= idx < len(existing):
            gesture = existing[idx]
            confirm = input(f"⚠️  Delete '{gesture.name}'? (y/n): ").strip().lower()
            if confirm == 'y':
                import shutil
                shutil.rmtree(gesture)
                print(f"✅ Deleted '{gesture.name}'")
        return None
        
    def collect_gesture(self, gesture_name):
        """Collect gesture samples"""
        gesture_path = self.dataset_path / gesture_name
        gesture_path.mkdir(exist_ok=True)
        
        existing_samples = len(list(gesture_path.glob("*.npy")))
        sample_count = existing_samples
        
        print(f"\n🎬 COLLECTING GESTURE: {gesture_name}")
        print(f"   Existing samples: {existing_samples}")
        print("-" * 60)
        print("\n📹 Camera Feed Instructions:")
        print("  • Press 's' to capture a sample")
        print("  • Press 'c' to continue (skip current frame)")
        print("  • Press 'ESC' or 'q' when done")
        print("\n⏱️  Starting in 3 seconds...")
        
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("❌ Cannot open camera!")
            return False
        
        # Set camera properties for better quality
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        import time
        time.sleep(3)
        
        frame_count = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Cannot read frame!")
                break
            
            frame_count += 1
            
            # Flip for selfie view
            frame = cv2.flip(frame, 1)
            h, w, c = frame.shape
            
            # Process hands
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = self.hands.process(img_rgb)
            
            # Draw grid
            cv2.line(frame, (w//2, 0), (w//2, h), (100, 100, 100), 1)
            cv2.line(frame, (0, h//2), (w, h//2), (100, 100, 100), 1)
            
            # Display info
            cv2.putText(frame, f"Gesture: {gesture_name}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.putText(frame, f"Samples: {sample_count}", (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.putText(frame, "Press 's' to save | 'ESC' to quit", (10, h-20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 1)
            
            hand_detected = False
            
            if result.multi_hand_landmarks:
                hand_detected = True
                for hand_landmarks in result.multi_hand_landmarks:
                    # Draw hand skeleton
                    self.mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                        self.mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
                    )
                    
                    # Extract landmarks
                    data = []
                    for lm in hand_landmarks.landmark:
                        data.extend([lm.x, lm.y, lm.z])
                    
                    if len(data) == 63:
                        # Highlight when ready to save
                        cv2.putText(frame, "HAND DETECTED - Ready to save", (10, h-50),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            if not hand_detected:
                cv2.putText(frame, "No hand detected - Position your hand in frame", (10, h-50),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow(f"Collecting: {gesture_name}", frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('s'):
                if result.multi_hand_landmarks and hand_detected:
                    np.save(f"{gesture_path}/{sample_count}.npy", data)
                    sample_count += 1
                    print(f"✅ Saved sample {sample_count}")
                else:
                    print("⚠️  No hand detected - move your hand into view")
            
            elif key == 27 or key == ord('q'):  # ESC or 'q'
                break
        
        self.cap.release()
        cv2.destroyAllWindows()
        
        new_samples = sample_count - existing_samples
        print(f"\n✅ Collection Complete!")
        print(f"   New samples: {new_samples}")
        print(f"   Total samples: {sample_count}")
        
        # Save collection metadata
        metadata = {
            "gesture": gesture_name,
            "timestamp": datetime.now().isoformat(),
            "samples_collected": new_samples,
            "total_samples": sample_count
        }
        
        with open(gesture_path / "metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        return True
        
    def run(self):
        """Main collection loop"""
        self.print_banner()
        self.show_instructions()
        
        while True:
            gesture = self.get_gesture_input()
            
            if gesture:
                self.collect_gesture(gesture)
                
                again = input("\n🔄 Collect another gesture? (y/n): ").strip().lower()
                if again != 'y':
                    break
        
        print("\n✅ Thank you for collecting gestures!")
        print("   Next step: Run 'python train_model.py' to train your model")
        print("\n")


if __name__ == "__main__":
    collector = GestureDataCollector()
    collector.run()
