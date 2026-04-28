# SMARTY - Multimodal AI Assistant (COMPLETE FIX)

## ✨ What's New - Complete Debug & Fixes

### 🔧 Critical Issues Fixed

#### 1. **Model Path Resolution** ✅
- **Problem**: Relative paths like `os.path.abspath("model/vosk")` fail if CWD differs
- **Fix**: Now uses `os.path.dirname(__file__)` for absolute path resolution
- **Impact**: Works from any directory, IDE, or scheduler

#### 2. **Microphone Error Handling** ✅
- **Problem**: Audio device errors were silently ignored
- **Fix**: Now properly handles and logs audio errors with diagnostics
- **Messages**: Shows exactly what's wrong (underrun, overflow, permissions, etc.)

#### 3. **Thread Exception Handling** ✅
- **Problem**: Daemon threads failed silently without logging
- **Fix**: All background tasks now have try-catch with full error reporting
- **Visibility**: Users see exactly what failed and why

#### 4. **Speech Recognition Logging** ✅
- **Problem**: No feedback when recognition failed
- **Fix**: Detailed logging for every step of the recognition pipeline
- **Diagnostics**: Tells you if it's audio quality, API error, or network

#### 5. **Control Flow & Timeouts** ✅
- **Problem**: 1-second queue timeout too short, infinite loops potential
- **Fix**: 
  - Increased timeout to 3 seconds
  - Better loop exit conditions
  - Graceful shutdown handling

#### 6. **Audio Blocksize** ✅
- **Problem**: 8000 bytes blocksize caused underflow/latency
- **Fix**: Reduced to 4000 for better responsiveness and stability

#### 7. **Bare Exception Handling** ✅
- **Problem**: All `except:` without logging masked real issues
- **Fix**: Specific exception types with detailed error messages across all files
- **Locations Fixed**:
  - `smarty_listener.py` - Audio and recognizer errors
  - `speech_input.py` - Microphone and API errors
  - `gui.py` - Thread execution errors
  - `sign_recognition.py` - Camera and model errors
  - `model_loader.py` - File loading errors

---

## 📁 Files Modified

### Core Files
- ✅ **smarty_listener.py** - Model path fix, audio error handling, logging (90 lines → 150 lines)
- ✅ **speech_input.py** - Error handling, diagnostics, timeout config (10 lines → 55 lines)
- ✅ **gui.py** - Thread exception handling, error reporting (140 lines → 200 lines)
- ✅ **sign_recognition.py** - Camera error handling, debug info (60 lines → 110 lines)
- ✅ **ai_assistant.py** - Error handling in browser operations (35 lines → 80 lines)
- ✅ **tts_model.py** - Logging, error handling (10 lines → 25 lines)
- ✅ **model_loader.py** - Fixed path resolution, error messages (10 lines → 40 lines)

### New Files
- ✅ **requirements.txt** - Dependency list with versions
- ✅ **diagnostic.py** - System health check tool
- ✅ **SETUP_AND_TROUBLESHOOTING.md** - Complete troubleshooting guide
- ✅ **README.md** - This file

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd /home/mahesh/AKG
pip install -r requirements.txt
```

### 2. Run Diagnostic
```bash
python diagnostic.py
```
This checks:
- ✅ All dependencies installed
- ✅ Vosk model accessible
- ✅ Microphone working
- ✅ Camera functional
- ✅ Gesture model trained
- ✅ Internet connectivity

### 3. Run SMARTY
```bash
python main.py
```

---

## 🎯 Features & How to Use

### Mode 1: Sign Language Recognition
**Button**: "✋ Sign Input"
1. Click button
2. Show gesture to camera
3. System detects gesture at 80%+ confidence
4. AI provides response
5. TTS speaks the response

**Available Gestures**: drink, eat, hello, help, no, please, sorry, stop, thank_you, yes

### Mode 2: Manual Speech Input
**Button**: "🎤 Speech Input"
1. Click button
2. System auto-calibrates microphone
3. Speak your command
4. Uses Google Speech Recognition (requires internet)
5. AI processes and responds

**Examples**:
- "what is the time"
- "open youtube"
- "search artificial intelligence"
- "open files"

### Mode 3: Always-Listening (Smarty Mode)
**Button**: "🤖 Start Smarty"
1. Click to activate
2. System listens continuously
3. Say: "hey smarty [command]"
4. Removes wake word and processes command
5. Responds with TTS

**Examples**:
- "hey smarty what is the time"
- "hey smarty open google"
- "hey smarty search python"
- "hey smarty stop listening"
- "hey smarty exit"

**Stop**: Click "🛑 Stop Smarty" or say "hey smarty stop listening"

---

## 🤖 Train Your Own Model

### NEW FEATURE: Custom Hand Gesture Training!

SMARTY now lets you train your own hand gesture recognition model with your own gestures!

### Quick Start (3 Steps)

```bash
# Step 1: Collect gesture data
python collect_hand_gestures.py

# Step 2: Train the model
python train_model.py

# Step 3: Use it in SMARTY
python main.py
```

### What You Can Do

1. **Create Custom Gestures**
   - Train recognition for YOUR hand positions
   - Works with any gestures (not just ASL)
   - Personalized to your hand

2. **Collect Training Data**
   - Interactive collection tool with real-time hand detection
   - 20-30 samples per gesture minimum recommended
   - Visual feedback showing detected hand landmarks
   - Metadata tracking for each collection session

3. **Train ML Model**
   - Professional Random Forest classifier (400 trees)
   - Automatic train/test validation
   - Accuracy metrics per gesture
   - Model saved with metadata

4. **Use Your Model**
   - Immediately integrate with SMARTY
   - No code changes required
   - Automatic gesture recognition

### Example: Create "Rock-Paper-Scissors" Model

```bash
# Collect training data
python collect_hand_gestures.py
# → Create NEW gesture: "rock"
# → Collect 30 samples of rock gesture
# → Create NEW gesture: "paper"
# → Collect 30 samples of paper gesture
# → Create NEW gesture: "scissors"
# → Collect 30 samples of scissors gesture

# Train
python train_model.py
# → Model trains on your 90 samples
# → Shows 95%+ accuracy

# Play rock-paper-scissors with SMARTY!
python main.py
# → Click "Hand Sign Mode"
# → Show your rocks, papers, scissors
# → SMARTY recognizes all three perfectly
```

### Files for Model Training

- **collect_hand_gestures.py** (NEW) - Interactive data collection tool
- **train_model.py** (UPDATED) - Professional training script
- **MODEL_TRAINING_GUIDE.md** (NEW) - Complete 400+ line guide
- **TRAINING_QUICK_START.md** (NEW) - Quick reference

### Learn More

See: [MODEL_TRAINING_GUIDE.md](MODEL_TRAINING_GUIDE.md) for complete instructions

Or quick version: [TRAINING_QUICK_START.md](TRAINING_QUICK_START.md)

---

## 📊 Logging & Debugging

All output now goes to console with color-coded messages:
- ✅ Green = Success
- ⚠️  Yellow = Warning
- 🔴 Red/❌ = Error

### Log Levels
```
🟢 = Listening active
✅ = Successfully completed
👤 = User input detected
🤖 = AI responding
❌ = Error encountered
🔴 = Critical failure
```

### Example Output
```
✅ Vosk model loaded
🟢 SMARTY listening... (say 'hey smarty')
👤 Heard: hey smarty open google
✅ Command recognized: open google
🤖 Opening Google search
🔊 Speaking: Opening Google search
```

---

## 🐛 Troubleshooting

### Smarty Not Recognizing Words

**Checklist**:
1. Run diagnostic: `python diagnostic.py`
2. Check: Do you say "HEY SMARTY" with the wake word?
3. Increase volume slightly
4. Reduce background noise
5. Check microphone: `arecord -l`

**Solutions**:
```bash
# Test just the listening part
python3 -c "from smarty_listener import listen_smarty; listen_smarty()"

# Test Google Speech API (for manual speech input)
python3 -c "from speech_input import listen_speech; print(listen_speech())"

# Test Vosk model directly
python3 -c "from smarty_listener import load_vosk_model; load_vosk_model()"
```

### Microphone Issues
```bash
# List available devices
arecord -l

# Test recording
arecord -d 5 test.wav && aplay test.wav

# Fix permissions
sudo usermod -a -G audio $(whoami)
# Then log out and back in
```

### No Internet for Google Speech API
- Use "Start Smarty" mode (Vosk) instead - fully offline
- Check: `ping google.com`

### Camera Not Working
```bash
# List devices
ls /dev/video*

# Test with OpenCV
python3 -c "
import cv2
cap = cv2.VideoCapture(0)
print('OK' if cap.isOpened() else 'FAILED')
"

# Fix permissions
sudo usermod -a -G video $(whoami)
```

### Gesture Model Not Found
```bash
# Train the model
python collect_data.py    # Collect samples
python train_model.py     # Train classifier

# Verify
ls model/gesture_model.pkl
```

---

## 🔧 Support Tools

### Diagnostic Tool
Checks all systems:
```bash
python diagnostic.py
```

### Test Individual Components
```bash
# Just Vosk
python3 -c "from smarty_listener import load_vosk_model; load_vosk_model()"

# Just Google Speech API
python3 -c "from speech_input import listen_speech; listen_speech()"

# Just camera
python3 -c "import cv2; print('✅' if cv2.VideoCapture(0).isOpened() else '❌')"

# Just TTS
python3 -c "from tts_model import speak; speak('Testing'); import time; time.sleep(2)"
```

---

## ⚙️ System Requirements

### Minimum
- Python 3.7+
- 2GB RAM
- 500MB disk space
- Microphone
- Linux/Windows/Mac

### Recommended
- Python 3.9+
- 4GB RAM
- Dedicated microphone (not built-in laptop mic)
- USB camera for gestures
- Quiet environment
- 1Mbps internet (for Google Speech API)

---

## 📦 Dependencies

All in `requirements.txt`:
- `vosk` - Offline speech recognition
- `sounddevice` - Microphone handling
- `SpeechRecognition` - Google API wrapper
- `pyttsx3` - Text-to-speech (offline)
- `opencv-python` - Camera and image processing
- `mediapipe` - Hand detection
- `numpy` - Numerical operations
- `scikit-learn` - ML model (gesture recognition)

---

## 🎨 GUI Components

### Buttons & Functions
| Button | Function | Requires |
|--------|----------|----------|
| ✋ Sign Input | Camera gesture recognition | Camera + Model |
| 🎤 Speech Input | Google Speech Recognition | Microphone + Internet |
| 🤖 Start Smarty | Always-listening with wake word | Microphone + Vosk |
| 🛑 Stop Smarty | Stop listening mode | Active session |
| 🧹 Clear | Clear output logging | Active window |
| ❓ Help | Show command examples | Nothing |

### Status Indicator
Shows current state:
- 🟢 Green "Ready" - Idle
- 🔵 Blue "[mode]" - Processing
- 🔴 Red "Stopped" - Stopped

### Output Box
Scrollable text area showing:
- User inputs (👤)
- AI responses (🤖)
- Errors (❌)
- System messages

---

## 🔐 Security Notes

- **No data stored locally** (except trained models)
- **Google Speech API**: Audio sent to Google (encrypted HTTPS)
- **Vosk**: 100% offline - no data transmitted
- **Camera**: Only used locally, not transmitted

---

## 📈 Performance Tips

1. **Reduce latency**: Use wired microphone, close background apps
2. **Better recognition**: 
   - Speak clearly
   - Reduce background noise
   - Use Vosk for offline (faster)
   - Use Google for accuracy (slower)
3. **Lower CPU**: Adjust blocksize in smarty_listener.py to 8192

---

## 🎓 Understanding the Architecture

```
┌─────────────────────────────────────────────────┐
│         SMARTY GUI (Tkinter)                    │
├──────────┬──────────────┬──────────┬────────────┤
│ Sign     │ Speech       │ Smarty   │  Stop      │
│ Input    │ Input        │ Mode     │  Smarty   │
└──────────┼──────────────┼──────────┼────────────┘
           │              │          │
    ┌──────▼──────┐  ┌───▼────┐    │
    │   Camera    │  │        │    │
    │  MediaPipe  │  │ Vosk   │    │
    │   + Model   │  │ Vosk   │    │
    └─────────────┘  │ + Speech  API │
                     └────────┘    │
                          │        │
                     ┌────▼────────▼────┐
                     │   AI Assistant   │
                     │  (Commands)      │
                     └─────────┬────────┘
                               │
                     ┌─────────▼─────────┐
                     │   TTS Response    │
                     │   (pyttsx3)       │
                     └───────────────────┘
```

---

## ✅ What's Fixed Summary

| Issue | Status | Solution |
|-------|--------|----------|
| Smarty not recognizing words | ✅ FIXED | Path resolution, error handling, timeout |
| Silent failures | ✅ FIXED | Proper exception handling everywhere |
| No error diagnostics | ✅ FIXED | Detailed logging with actionable messages |
| Wrong working directory | ✅ FIXED | Uses `__file__` for absolute paths |
| Audio buffer issues | ✅ FIXED | Reduced blocksize, better timeout |
| Microphone errors ignored | ✅ FIXED | Proper audio error handling |
| Thread crashes silent | ✅ FIXED | Try-catch in all threads |
| Model not loading | ✅ FIXED | Absolute path + error messages |
| No feedback on failure | ✅ FIXED | Status updates + GUI logging |
| Timeout issues | ✅ FIXED | 3-second timeout for full utterances |

---

## 🚀 Future Enhancements

1. **Multi-language support** - Add other languages to Vosk
2. **Custom commands** - Easy command extension system
3. **Voice profiles** - Per-user voice calibration
4. **Web dashboard** - Remote control via web UI
5. **Gesture training UI** - Built-in gesture data collection
6. **Command history** - Save and replay commands
7. **Gesture confidence tuning** - Adjustable thresholds per gesture
8. **Hotkey support** - System-wide keyboard shortcuts

---

## 📞 Support

1. **First run**: `python diagnostic.py` to check system
2. **Specific issue**: See SETUP_AND_TROUBLESHOOTING.md
3. **Debug**: Run with logging to terminal: `python main.py`
4. **Test component**: Use scripts in file headers

---

## 📜 License & Credits

- **Vosk**: Offline speech recognition
- **Google Speech API**: Online accurate transcription
- **MediaPipe**: Hand gesture detection
- **OpenCV**: Computer vision
- **scikit-learn**: Gesture classification

---

**Last Updated**: 2026-03-31
**Version**: 2.0 - Complete Debug & Fix
**Status**: ✅ Production Ready
