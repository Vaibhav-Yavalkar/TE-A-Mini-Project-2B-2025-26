# SMARTY Project - Complete Setup & Troubleshooting Guide

## 📋 Quick Start

### Prerequisites
- Python 3.7+
- Microphone connected and working
- Camera (for gesture recognition)
- Internet connection (for Google Speech API)

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Verify Vosk model:**
```bash
ls -la model/vosk/
```
Should show: `am/`, `conf/`, `graph/`, `ivector/`, `README`

3. **Run the application:**
```bash
python main.py
```

---

## 🔧 Component Overview

### 1. **smarty_listener.py** - Always-Listening Mode
- Uses **Vosk** (offline speech recognition)
- Listens for wake words: "smarty", "smart", "hey smarty"
- Returns: Just the command without wake word
- **Status Messages:**
  - 🟢 SMARTY listening... = Ready
  - ✅ Vosk model loaded = Configuration OK
  - 🔴 Model not loaded = Critical error (check troubleshooting)
  - 📝 Partial result = User is still speaking
  - 👤 Heard: [text] = Command detected

### 2. **speech_input.py** - Manual Speech Input
- Uses **Google Speech Recognition API** (online)
- Requires internet connection
- Auto-calibrates for ambient noise
- Returns: Full recognized text
- **Status Messages:**
  - 🎤 Listening... = Capturing audio
  - ✅ Audio captured successfully = Ready for recognition
  - 🤖 Recognizing speech with Google... = Processing
  - ✅ Recognized: [text] = Success
  - ⚠️ Could not understand audio = Audio too quiet/unclear

### 3. **ai_assistant.py** - Command Processing
- Processes recognized text
- Supports: Time, Date, Search, Open Programs, Exit
- Extensible for custom commands

### 4. **sign_recognition.py** - Gesture Recognition
- Uses **MediaPipe** for hand detection
- Uses trained ML model for gesture classification
- Requires: camera, trained gesture_model.pkl
- Confidence threshold: 80%

### 5. **tts_model.py** - Text-to-Speech
- Uses **pyttsx3** (offline)
- Speaks responses
- No internet required

---

## 🐛 Troubleshooting

### ❌ "Vosk model not found" Error

**Symptom:** 
```
🔴 Model not found at: /home/mahesh/AKG/model/vosk
```

**Solution:**
```bash
# Check if model directory exists
ls -la model/vosk/

# If missing, check for zip file
ls -la vosk-model*.zip

# If zip exists, extract it:
unzip vosk-model-small-en-us-0.15.zip
mv vosk-model-small-en-us-0.15 model/vosk
```

---

### ❌ Microphone Not Found

**Symptom:**
```
Error opening speech input:
→ Microphone device not found or not accessible
```

**Solution:**

1. **List audio devices:**
```bash
arecord -l
```

2. **Check permissions:**
```bash
# Check if user is in audio group
groups $USER

# Add to audio group if needed
sudo usermod -a -G audio $(whoami)

# Log out and back in, or use:
newgrp audio
```

3. **Verify microphone works:**
```bash
# Record 3 seconds of audio
arecord -d 3 test.wav

# Play it back
aplay test.wav

# With Python
python3 -c "
import speech_recognition as sr
r = sr.Recognizer()
with sr.Microphone() as source:
    print('Recording... speak now')
    audio = r.listen(source, timeout=5)
    print('Done')
"
```

---

### ❌ Camera Not Working for Gesture Recognition

**Symptom:**
```
❌ Camera not accessible
```

**Solution:**

1. **List video devices:**
```bash
ls /dev/video*
```

2. **Check permissions:**
```bash
# Add to video group
sudo usermod -a -G video $(whoami)
newgrp video
```

3. **Test camera:**
```bash
# Using OpenCV
python3 -c "
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    ret, frame = cap.read()
    if ret:
        print('Camera works!')
    else:
        print('Cannot read from camera')
else:
    print('Cannot open camera')
cap.release()
"
```

---

### ❌ "Google Speech Recognition API error"

**Symptom:**
```
🔴 Google Speech API error: [Errno -1] Transport endpoint not connected
```

**Causes:**
1. **No internet connection** - Google API requires internet
2. **API rate limited** - Too many requests too fast
3. **Network firewall** - Blocking Google's servers

**Solution:**

1. **Check internet:**
```bash
ping -c 3 google.com
```

2. **Use offline mode** (Vosk):
- Click "Start Smarty" instead of "Speech Input"
- Vosk works without internet

3. **Wait and retry:**
- If rate-limited, wait 1-2 minutes before trying again

---

### ❌ Audio Underrun/Overflow Errors

**Symptom:**
```
🔴 Audio device error: input underflow
```

Or:
```
🔴 Audio device error: input overflow
```

**Causes:**
- Audio device buffer too small
- High CPU usage
- USB audio device with connection issues

**Solution:**

1. **Reduce system load:**
```bash
killall firefox  # Close heavy apps
killall chrome
```

2. **Adjust block size in smarty_listener.py:**
```python
# Try different blocksize values: 2048, 4096, 8192
blocksize=4096,  # Currently set to this
```

3. **Increase buffer:**
```bash
# Edit: /etc/modprobe.d/alsa-base.conf (if it exists)
# Or try different USB port if using USB microphone
```

---

### ❌ Low Speech Recognition Confidence

**Symptom:**
```
👤 Heard: gibberish or empty results
```

**Causes:**
1. Background noise too loud
2. Speaking too quietly
3. Accent/dialect not recognized well

**Solutions:**

1. **Reduce background noise:**
   - Find quieter room
   - Turn off fans, music, TV
   - Use better microphone

2. **Speak clearly:**
   - Slow down slightly
   - Enunciate each word
   - Louder volume

3. **Test phrase detection:**
```bash
python3 -c "
from smarty_listener import listen_smarty
cmd = listen_smarty()
if cmd:
    print(f'Got command: {cmd}')
else:
    print('Could not detect wake word')
"
```

---

### ❌ Gesture Model Not Trained

**Symptom:**
```
❌ Model not found at: /home/mahesh/AKG/model/gesture_model.pkl
```

**Solution:**

1. **Check if model exists:**
```bash
ls -la model/gesture_model.pkl
```

2. **Train the model:**
```bash
python collect_data.py  # Collect gesture samples
python train_model.py   # Train the model
```

3. **Verify after training:**
```bash
ls -la model/gesture_model.pkl
```

---

### ❌ Gesture Recognition Low Accuracy

**Symptom:**
```
Confidence: 45.23%  (Below 80% threshold)
```

**Solutions:**

1. **Collect more training data:**
```bash
python collect_data.py
# Make sure to collect various angles and distances
```

2. **Lower confidence threshold:**
```python
# In sign_recognition.py, line ~70:
if confidence > 0.65:  # Change from 0.80
    return pred_label
```

3. **Improve lighting:**
   - Well-lit environment
   - Avoid shadows
   - Camera should see hands clearly

---

### ❌ Gestures Not Being Detected

**Symptom:**
```
📹 Camera opened - show gesture to camera
No Hand Detected  (stays for 10+ seconds)
```

**Solutions:**

1. **Check hand visibility:**
   - Make sure hands are in frame
   - Face camera directly
   - Ensure good lighting

2. **Verify MediaPipe is working:**
```bash
python3 -c "
import mediapipe as mp
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
print('MediaPipe works!')
"
```

---

## 📊 Running Tests

### Test Individual Components

**Test Vosk model:**
```bash
python3 << 'EOF'
from smarty_listener import load_vosk_model
model = load_vosk_model()
if model:
    print("✅ Vosk model working")
else:
    print("❌ Vosk model failed")
EOF
```

**Test Microphone:**
```bash
python3 << 'EOF'
import speech_recognition as sr
r = sr.Recognizer()
try:
    with sr.Microphone() as source:
        print("🎤 Say something...")
        audio = r.listen(source, timeout=5)
        text = r.recognize_google(audio)
        print(f"✅ Google API: {text}")
except Exception as e:
    print(f"❌ Error: {e}")
EOF
```

**Test Camera:**
```bash
python3 << 'EOF'
from sign_recognition import run_gesture_once
result = run_gesture_once()
if result:
    print(f"✅ Gesture recognized: {result}")
else:
    print("❌ Gesture recognition failed")
EOF
```

**Test TTS:**
```bash
python3 << 'EOF'
from tts_model import speak
speak("Hello, this is a test")
import time
time.sleep(2)
EOF
```

---

## 🚀 Performance Tips

1. **Reduce latency:**
   - Use wired microphone (lower latency than USB)
   - Close background applications
   - Reduce audio blocksize (currently 4000)

2. **Improve recognition:**
   - Use Vosk for always-on (faster, offline)
   - Use Google Speech for precise transcription
   - Add more wake word variations

3. **Monitor system:**
```bash
# Check CPU/memory usage while running
watch -n 1 'ps aux | grep python'

# Or use
top -p $(pgrep -f main.py)
```

---

## 📝 Logging & Debugging

All components now use Python logging. Logs show:
- ✅ Successful operations
- ⚠️ Warnings
- 🔴 Errors with diagnostics
- 📝 Debug info

**Check logs from terminal:**
```bash
# All logs shown in terminal when running:
python main.py

# Search for specific errors:
python main.py 2>&1 | grep "Error"
python main.py 2>&1 | grep "🔴"
```

---

## 🎯 Quick Fix Checklist

Before contacting support, verify:

- [ ] Python 3.7+ installed: `python3 --version`
- [ ] Dependencies installed: `pip list | grep vosk`
- [ ] Vosk model exists: `ls model/vosk/am/`
- [ ] Microphone works: `arecord -d 2 test.wav && aplay test.wav`
- [ ] Camera works: Check camera app (cheese, guvcview)
- [ ] Internet connected: `ping google.com`
- [ ] Running from correct directory: `pwd` should show `/home/mahesh/AKG`
- [ ] Model trained: `ls model/gesture_model.pkl`

---

## 🔗 Useful Resources

- **Vosk**: https://alphacephei.com/vosk/
- **MediaPipe**: https://mediapipe.dev/
- **SpeechRecognition**: https://github.com/Uberi/speech_recognition
- **pyttsx3**: https://github.com/nateshmbhat/pyttsx3

---

Generated: 2026-03-31
Version: 2.0 (Complete Debug Fix)
