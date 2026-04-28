# Speech Recognition System Analysis - SMARTY Project

## 📋 Executive Summary

The SMARTY system implements a dual-mode speech recognition architecture with critical configuration and error handling issues that could cause speech recognition failures. The system uses **Vosk** (offline) for wake-word listening and **Google Speech Recognition API** (online) for manual input, but both implementations have significant vulnerabilities.

---

## 1️⃣ smarty_listener.py - Wake-Word Recognition System

### Architecture Overview
```
Audio Input (Microphone) 
    ↓
sounddevice.RawInputStream (16kHz, 16-bit mono)
    ↓
Queue (async audio frames)
    ↓
Vosk KaldiRecognizer (local model)
    ↓
JSON parsing + wake word detection
    ↓
Command extraction and return
```

### Key Components

#### Model Loading
```python
model_path = os.path.abspath("model/vosk")
# ⚠️ Issue: Relative path depends on current working directory
# ⚠️ Running from different directory will fail
```

#### Audio Callback
```python
def callback(indata, frames, time, status):
    if status:
        print("⚠️ Audio status:", status)  # ⚠️ Status ignored, not handled
    q.put(bytes(indata))
```

#### Wake-Word Configuration
```python
WAKE_WORDS = ["smarty", "smart", "hey smarty"]
# Flexible matching: if any(w in text for w in WAKE_WORDS)
```

#### Processing Loop
- Listens for KaldiRecognizer results (pre-finalized segments)
- Extracts text from JSON response
- Detects wake words with substring matching
- Removes wake words from command
- Returns cleaned command

### Current Behavior
✅ **Works:**
- Basic wake-word detection
- Model loading and KaldiRecognizer initialization
- Audio streaming to recognizer
- Command extraction

❌ **Problems:**
- Audio status errors are silently ignored (line 18)
- 1-second queue timeout can miss audio frames
- No validation that audio is actually being captured
- Bare exception catching with minimal logging
- Uses `os.path.abspath()` with relative path (working directory dependent)

---

## 2️⃣ speech_input.py - Manual Speech Input

### Architecture
```
Microphone (sr.Microphone)
    ↓
SpeechRecognizer.listen()
    ↓
Google Speech Recognition API (online)
    ↓
Text result or exception
```

### Implementation Issues

```python
def listen_speech():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening...")
        audio = r.listen(source)
    
    try:
        text = r.recognize_google(audio)
        return text
    except:  # ⚠️ Critical issue: bare except + no logging
        return None
```

### Critical Problems

❌ **Major Issues:**
1. **Bare Exception Handling**: Catches ALL exceptions without logging
   - Network errors (internet required)
   - Audio processing errors
   - Google API failures
   - No way to diagnose failures
2. **No Feedback**: User gets "None" with no indication why it failed
3. **Requires Internet**: Unlike Vosk, this absolutely depends on network connectivity
4. **No Retry Logic**: Single attempt, no fallback
5. **No Timeout Configuration**: Uses default timeout, may hang on network issues
6. **No API Key Management**: Google API could fail silently

---

## 3️⃣ main.py - Application Entry Point

```python
from gui import start_gui

if __name__ == "__main__":
    start_gui()
```

✅ Simple and correct  
❌ No error handling at startup level

---

## 4️⃣ gui.py - Integration & Flow

### Main Flow
```
GUI Initialization (Tkinter)
    ↓
Buttons mapped to threaded tasks:
  - Sign Input → run_gesture_once()
  - Speech Input → listen_speech()
  - Start Smarty → listen_smarty() loop
  - Stop Smarty → control_flag["active"] = False
```

### Threading Implementation
```python
# Each action runs in daemon thread to prevent GUI blocking
threading.Thread(target=task, daemon=True).start()
```

✅ **Good:**
- Threading prevents GUI freezing
- Status updates provide user feedback

❌ **Problems:**
- No exception handling in threads (fails silently)
- No way to monitor thread health
- Daemon threads don't report errors to main thread
- Smarty mode loop has infinite loop potential (while smarty_running["active"])

### Smarty Mode Loop
```python
while smarty_running["active"]:
    command = listen_smarty()
    # ... process command
    # Only exits if response == "stop" or "exit"
```

⚠️ **Issue**: If `listen_smarty()` returns None (model not loaded), loop continues calling it indefinitely

---

## 5️⃣ Configuration & Model Paths

### Current Setup
```
/home/mahesh/AKG/
├── model/vosk/          # Expected Vosk model directory
│   ├── am/              # Acoustic model
│   ├── conf/            # Configuration
│   ├── graph/           # Recognition graph
│   └── ivector/         # i-vector model
├── vosk-model-small-en-us-0.15.zip        # ⚠️ ZIP file exists
├── vosk-model-small-en-us-0.15.zip.1      # ⚠️ Duplicate file
```

### Path Resolution Issues

1. **Relative Path Problem**
   ```python
   model_path = os.path.abspath("model/vosk")
   ```
   - Works only if pwd is `/home/mahesh/AKG/`
   - Breaks if launched from: `/home/mahesh/`, IDE, scheduler, etc.
   - **Fix**: Use `os.path.dirname(__file__)` instead

2. **ZIP File Not Extracted**
   - `.zip` files exist but are not being used
   - Actual model appears to be in `model/vosk/` (good)
   - Duplicate `.zip.1` file suggests extraction issues at some point

---

## 6️⃣ Error Handling Summary

| Component | Error Handling | Severity |
|-----------|---|---|
| smarty_listener.py | Audio status printed but ignored | 🔴 High |
| | Bare except in main loop | 🟡 Medium |
| | No model validation | 🔴 High |
| speech_input.py | Bare except with no logging | 🔴 Critical |
| | No network error handling | 🔴 High |
| | No timeout config | 🟡 Medium |
| gui.py | No thread exception handling | 🔴 High |
| | Silent failures in daemon threads | 🔴 High |
| main.py | No startup validation | 🟡 Medium |

---

## 🔴 Critical Issues Causing Speech Recognition Failure

### Issue #1: Model Path Resolution
**Problem**: `os.path.abspath("model/vosk")` fails if CWD ≠ `/home/mahesh/AKG/`

**When it fails**:
- Running from VS Code debug
- Running from parent directory
- Running from IDE
- Running from cron/scheduler

**Result**: Model loads as None → `listen_smarty()` returns None immediately

### Issue #2: Bare Exception Handling
**Problem**: Exceptions in threads/try-except are silently swallowed

**When it fails**:
- Microphone not accessible
- Audio permission denied
- Vosk model corrupted
- No feedback to user about what failed

**Result**: User gets "No speech recognized" with no diagnostic info

### Issue #3: Audio Status Ignored
**Problem**: Audio device errors are printed but not acted upon

**When it fails**:
- Underrun/overflow in audio device
- Device disconnected mid-recognition
- Sample rate mismatch

**Result**: Recognition continues with corrupted audio data

### Issue #4: No Microphone Validation
**Problem**: No check if microphone is accessible before starting

**When it fails**:
- Microphone unplugged
- Permission denied on `/dev/snd/` (Linux)
- Device index wrong

**Result**: Silent failure with no error message

### Issue #5: Two Different Speech Recognition Systems
**Problem**: Inconsistent behavior between `speech_input.py` (online) and `smarty_listener.py` (offline)

**When it fails**:
- No internet: `speech_input.py` fails silently
- Offline mode: `smarty_listener.py` required but may have wrong model path
- Users don't know which system is being used

**Result**: Unpredictable recognition failures

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────┐
│ GUI: main.py → start_gui() → gui.py                 │
└────────────────┬────────────────────────────────────┘
                 │
        ┌────────┴────────┬─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
   ✋ Sign Input      🎤 Speech Input   🤖 Smarty Mode
        │                 │                 │
        │                 ▼                 ▼
        │          speech_input.py   smarty_listener.py
        │                 │                 │
        │                 ▼                 ▼
        │          SR.recognize_google() Vosk KaldiRecognizer
        │                 │                 │
        │                 ▼                 ▼
        │         Google API            model/vosk/
        │         (ONLINE)              (OFFLINE)
        │                 │                 │
        └────────┬────────┴─────────────────┘
                 │
                 ▼
          ai_assistant.py
                 │
                 ▼
           tts_model.py (pyttsx3)
                 │
                 ▼
              Speaker Output
```

---

## ✅ Recommended Fixes

### Immediate (Critical)

1. **Fix Model Path** (smarty_listener.py line 14)
   ```python
   # ❌ Current
   model_path = os.path.abspath("model/vosk")
   
   # ✅ Fixed
   model_path = os.path.join(os.path.dirname(__file__), "model", "vosk")
   ```

2. **Add Logging to speech_input.py** (line 13)
   ```python
   except Exception as e:
       print(f"❌ Speech recognition error: {e}")
       return None
   ```

3. **Validate Audio Device** (smarty_listener.py before line 46)
   ```python
   try:
       with sd.RawInputStream(...) as stream:
           # Check if we can read data
           test_data = q.get(timeout=2)
           if not test_data:
               print("❌ No audio data received")
               return None
   ```

### Short-term (High Priority)

4. **Add Thread Exception Handling** (gui.py threading sections)
   ```python
   def task():
       try:
           # ... existing code
       except Exception as e:
           log(f"❌ Error: {e}")
           status.config(text="Error", fg="red")
   ```

5. **Standardize Speech Recognition** - Choose one system:
   - Use only Vosk (offline, reliable) - recommended
   - Or implement fallback: try Vosk → fallback to Google API

### Long-term

6. **Configuration File**: Create `config.json` for paths and settings
7. **Logging Framework**: Replace `print()` with proper logging
8. **Health Checks**: Add startup validation for all components
9. **Graceful Degradation**: Disable unavailable features instead of failing

---

## 🎯 Testing Checklist

- [ ] Test with Vosk model missing → should show clear error
- [ ] Test with microphone unplugged → should show clear error
- [ ] Test running from different directory → should work
- [ ] Test with audio device errors → should handle gracefully
- [ ] Test internet disconnection in speech_input.py → should show error
- [ ] Test Smarty mode infinite listening → should respond to all wake words
- [ ] Test exception in thread → should not crash GUI
- [ ] Verify audio data actually flows through queue

---

## 📝 Summary Table

| Component | Status | Main Issue | Impact |
|-----------|--------|-----------|--------|
| smarty_listener.py | ⚠️ Partial | Bad path resolution | High |
| speech_input.py | ❌ Broken | No error info, requires internet | High |
| gui.py | ⚠️ Risky | No thread error handling | High |
| Model Loading | ❌ Fragile | Relative path dependency | Critical |
| Error Handling | ❌ Poor | Silent failures everywhere | Critical |

**Overall Status**: 🔴 **System will have frequent speech recognition failures due to path resolution, error handling gaps, and audio validation issues.**
