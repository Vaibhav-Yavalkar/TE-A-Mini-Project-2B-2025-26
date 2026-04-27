#!/usr/bin/env python3
"""
Test script for continuous gesture recognition
Shows how the camera stays open and recognizes multiple gestures
"""

import time
import logging
from sign_recognition import start_continuous_recognition, get_detected_gesture, stop_continuous_recognition

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def test_continuous_recognition():
    """Test continuous gesture recognition"""
    
    print("\n" + "="*60)
    print("🎥 CONTINUOUS GESTURE RECOGNITION TEST")
    print("="*60)
    print("\n✅ Camera will stay OPEN and keep recognizing gestures")
    print("✅ Show different hand gestures to the camera")
    print("✅ Each detected gesture will be printed here")
    print("✅ Close the camera window to stop\n")
    
    # Start continuous recognition
    session = start_continuous_recognition()
    
    if not session:
        print("❌ Failed to start camera!")
        return
    
    print("📹 Camera started - monitoring for gestures...")
    time.sleep(2)  # Give camera time to warm up
    
    gesture_count = 0
    start_time = time.time()
    
    try:
        print("\n🎙️  Waiting for gestures... (close camera window to stop)\n")
        
        while True:
            # Check for detected gestures (now returns a list)
            gestures = get_detected_gesture()
            
            for gesture, confidence in gestures:
                gesture_count += 1
                print(f"\n🎉 [{gesture_count}] Detected: {gesture} 📊 Confidence: {confidence*100:.1f}%")
            
            time.sleep(0.2)  # Check frequently
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopping...")
    finally:
        stop_continuous_recognition()
        elapsed = time.time() - start_time
        print(f"\n📊 Summary:")
        print(f"   Total time: {elapsed:.1f} seconds")
        print(f"   Gestures detected: {gesture_count}")
        if gesture_count > 0:
            print(f"   Average: {gesture_count/elapsed:.1f} gestures/sec")
        print("\n✅ Test complete!\n")


if __name__ == "__main__":
    test_continuous_recognition()
