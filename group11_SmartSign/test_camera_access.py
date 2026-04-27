#!/usr/bin/env python3
"""
Test script to verify camera can be accessed multiple times without hanging
"""

import time
import sys

def test_camera_repeated_access():
    """Test camera access 3 times in a row"""
    print("\n" + "="*60)
    print("🔬 CAMERA ACCESS TEST - Repeated Calls")
    print("="*60)
    
    from sign_recognition import run_gesture_once
    
    for attempt in range(3):
        print(f"\n[Attempt {attempt + 1}/3] Accessing camera...")
        print("⏱️  The camera window will open for 5 seconds.")
        print("   Press 'ESC' to exit, or wait for timeout.")
        print("   Make a hand gesture to test recognition.\n")
        
        start = time.time()
        try:
            result = run_gesture_once()
            elapsed = time.time() - start
            
            if result:
                print(f"✅ Gesture Recognized: {result} (took {elapsed:.1f}s)")
            else:
                print(f"⏱️  No gesture detected (took {elapsed:.1f}s)")
                
        except Exception as e:
            print(f"❌ Error: {type(e).__name__}: {e}")
            return False
        
        # Wait before next attempt
        if attempt < 2:
            print(f"\n⏳ Waiting 2 seconds before next attempt...")
            time.sleep(2)
    
    print("\n" + "="*60)
    print("✅ TEST PASSED - Camera works on repeated access!")
    print("="*60 + "\n")
    return True

if __name__ == "__main__":
    success = test_camera_repeated_access()
    sys.exit(0 if success else 1)
