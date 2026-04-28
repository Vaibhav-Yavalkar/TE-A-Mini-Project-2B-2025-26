#!/usr/bin/env python3
"""
Quick test of sign recognition with current settings
"""

import cv2
import mediapipe as mp
import numpy as np
import logging
from sign_recognition import run_gesture_once

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def test_sign_recognition():
    """Test sign recognition"""
    print("\n" + "="*70)
    print("  SIGN RECOGNITION TEST")
    print("="*70)
    
    print("\n📋 TEST MODE ACTIVATED")
    print("\nInstructions:")
    print("  1. Keep your hand in front of the camera")
    print("  2. Show one of these gestures for 2-3 seconds:")
    print("     • drink, eat, hello, help, no, please, sorry, stop, thank_you, yes")
    print("     • open google (for multi-word gesture)")
    print("  3. Hold the gesture steady")
    print("  4. System will recognize after 3 consistent frames\n")
    
    input("Press ENTER when ready to test...")
    
    gesture = run_gesture_once()
    
    if gesture:
        print(f"\n✅ SUCCESS! Recognized: {gesture}")
    else:
        print(f"\n❌ No gesture recognized")
        print("\nTroubleshooting:")
        print("  • Make sure gesture is one of the trained ones")
        print("  • Keep hand clearly visible")
        print("  • Check lighting conditions")
        print("  • Try holding gesture longer")

if __name__ == "__main__":
    test_sign_recognition()
