#!/usr/bin/env python3
"""
SMARTY System Diagnostic Tool
Tests all components and reports status
"""

import sys
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_imports():
    """Test if all required packages are installed"""
    print("\n" + "="*60)
    print("🧪 TESTING DEPENDENCIES")
    print("="*60)
    
    packages = {
        'cv2': 'OpenCV',
        'mediapipe': 'MediaPipe',
        'vosk': 'Vosk',
        'sounddevice': 'SoundDevice',
        'speech_recognition': 'Speech Recognition',
        'pyttsx3': 'Text-to-Speech',
        'numpy': 'NumPy',
        'sklearn': 'Scikit-Learn'
    }
    
    missing = []
    for module, name in packages.items():
        try:
            __import__(module)
            print(f"✅ {name:20} - OK")
        except ImportError:
            print(f"❌ {name:20} - MISSING")
            missing.append(name)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    return True


def test_vosk_model():
    """Test Vosk model loading"""
    print("\n" + "="*60)
    print("🎙️  TESTING VOSK SPEECH MODEL")
    print("="*60)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, "model", "vosk")
    
    print(f"Looking for model at: {model_path}")
    
    if not os.path.exists(model_path):
        print(f"❌ Model directory not found")
        print(f"   Expected: {model_path}")
        return False
    
    required_dirs = ['am', 'conf', 'graph', 'ivector']
    for d in required_dirs:
        dir_path = os.path.join(model_path, d)
        if os.path.exists(dir_path):
            print(f"✅ {d:10} - Found")
        else:
            print(f"❌ {d:10} - Missing")
            return False
    
    try:
        from vosk import Model
        model = Model(model_path)
        print("\n✅ Vosk model loads successfully")
        return True
    except Exception as e:
        print(f"\n❌ Vosk model load failed: {e}")
        return False


def test_microphone():
    """Test microphone access"""
    print("\n" + "="*60)
    print("🎤 TESTING MICROPHONE")
    print("="*60)
    
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        print(f"Found {len(devices)} audio devices:")
        for i, dev in enumerate(devices):
            if dev['max_input_channels'] > 0:
                print(f"  [{i}] {dev['name']}")
        
        # Try to open default microphone
        with sd.RawInputStream(samplerate=16000, channels=1, dtype='int16'):
            print("\n✅ Microphone access OK")
            return True
    except Exception as e:
        print(f"❌ Microphone test failed: {e}")
        print("   Troubleshooting:")
        print("   1. Check: ls /dev/audio* /dev/dsp*")
        print("   2. Check permissions: groups $USER")
        print("   3. Add to audio group: sudo usermod -a -G audio $USER")
        return False


def test_camera():
    """Test camera access"""
    print("\n" + "="*60)
    print("📷 TESTING CAMERA")
    print("="*60)
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot open camera at /dev/video0")
            print("   Troubleshooting:")
            print("   1. Check: ls /dev/video*")
            print("   2. Check permissions: sudo usermod -a -G video $USER")
            print("   3. Try: v4l2-ctl --all")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            print(f"✅ Camera opens successfully")
            print(f"   Resolution: {frame.shape[1]}x{frame.shape[0]}")
            return True
        else:
            print("❌ Camera cannot capture frames")
            return False
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False


def test_gesture_model():
    """Test gesture model loading"""
    print("\n" + "="*60)
    print("🤖 TESTING GESTURE MODEL")
    print("="*60)
    
    try:
        from model_loader import load_model
        model = load_model()
        if model:
            print("✅ Gesture model loads successfully")
            print(f"   Classes: {list(model.classes_)}")
            return True
        else:
            print("❌ Gesture model failed to load")
            print("   Solution: Run 'python collect_data.py' then 'python train_model.py'")
            return False
    except Exception as e:
        print(f"❌ Gesture model test failed: {e}")
        return False


def test_internet():
    """Test internet connectivity"""
    print("\n" + "="*60)
    print("🌐 TESTING INTERNET CONNECTIVITY")
    print("="*60)
    
    try:
        import socket
        socket.create_connection(("google.com", 443), timeout=3)
        print("✅ Internet connection OK (can reach Google)")
        return True
    except (socket.timeout, socket.error):
        print("❌ No internet connection or blocked")
        print("   Note: Google Speech Recognition requires internet")
        print("   Use Vosk mode ('Start Smarty') as offline alternative")
        return False


def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "SMARTY SYSTEM DIAGNOSTIC TOOL".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    results = {
        "Dependencies": test_imports(),
        "Vosk Model": test_vosk_model(),
        "Microphone": test_microphone(),
        "Camera": test_camera(),
        "Gesture Model": test_gesture_model(),
        "Internet": test_internet(),
    }
    
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    
    for component, status in results.items():
        status_str = "✅ OK" if status else "❌ FAILED"
        print(f"{component:20} - {status_str}")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All systems ready! Run 'python main.py' to start SMARTY")
    else:
        print("\n⚠️  Some components need fixing. See troubleshooting above.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
