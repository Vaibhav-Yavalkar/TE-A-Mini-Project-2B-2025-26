import queue
import sounddevice as sd
import json
import os
import logging
import numpy as np
from vosk import Model, KaldiRecognizer
import speech_recognition as sr

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 🔥 Flexible wake words
WAKE_WORDS = ["it"]
WAKE_WORD_CONFIDENCE_THRESHOLD = 0.5  # Lower threshold for single-word detection
ALWAYS_ON_MODE = True  # Listen for commands without saying "it"

q = queue.Queue()
audio_captured = {"frames": 0}

def callback(indata, frames, time, status):
    """Callback for audio stream - handles audio chunks"""
    if status:
        # Log only overflow/underflow errors, not expected status messages
        if str(status):
            logger.debug(f"Audio status: {status}")
    
    try:
        # Convert to bytes and apply preprocessing
        audio_data = bytes(indata)
        audio_captured["frames"] += 1
        q.put(audio_data)
    except Exception as e:
        logger.error(f"❌ Error in audio callback: {e}")


# -------- LOAD MODEL --------
def load_vosk_model():
    # Use __file__ to get absolute path relative to this script's location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, "model", "vosk")
    logger.info(f"🔍 Loading Vosk model from: {model_path}")

    if not os.path.exists(model_path):
        logger.error(f"🔴 Model not found at: {model_path}")
        logger.error(f"   Script location: {script_dir}")
        logger.error(f"   Checked for: {os.path.join(script_dir, 'model', 'vosk')}")
        return None

    try:
        model = Model(model_path)
        logger.info("✅ Vosk model loaded successfully")
        return model
    except Exception as e:
        logger.error(f"🔴 Model load error: {e}")
        logger.error(f"   Check if model files are corrupted or missing")
        return None


model = load_vosk_model()
if model is None:
    logger.warning("⚠️ Warning: Vosk model failed to load. Speech recognition will not work.")


# -------- HELPER: DETECT WAKE WORD WITH VOSK --------
def detect_wake_word_vosk(timeout_seconds=10):
    """
    Use Vosk to detect wake word with better sensitivity.
    
    Returns:
        str: Wake word detected, or None if not found
    """
    if model is None:
        return None

    samplerate = 16000
    try:
        with sd.RawInputStream(
            samplerate=samplerate,
            blocksize=4000,
            dtype='int16',
            channels=1,
            callback=callback
        ):
            rec = KaldiRecognizer(model, samplerate)
            rec.SetWords(WAKE_WORDS)  # Focus on wake words
            
            silent_count = 0
            frames_processed = 0
            max_frames = int(samplerate / 4000 * timeout_seconds)

            while frames_processed < max_frames:
                if not rec.AcceptWaveform(q.get(timeout=1)):
                    # Partial result
                    partial = json.loads(rec.PartialResult())
                    partial_text = partial.get("result", [])
                    if partial_text:
                        text = " ".join([w.get("conf", "") for w in partial_text])
                        for wake_word in WAKE_WORDS:
                            if wake_word in text.lower():
                                logger.info(f"✅ Wake word '{wake_word}' detected!")
                                return wake_word
                else:
                    # Final result
                    result = json.loads(rec.Result())
                    text = result.get("text", "").lower().strip()
                    
                    if text:
                        logger.info(f"📝 Heard: {text}")
                        for wake_word in WAKE_WORDS:
                            if wake_word in text:
                                logger.info(f"✅ Wake word '{wake_word}' detected!")
                                return wake_word
                
                frames_processed += 1
                
    except queue.Empty:
        pass
    except Exception as e:
        logger.debug(f"Wake word detection error: {e}")
    
    return None


# -------- HELPER: FALLBACK TO GOOGLE SPEECH --------
def recognize_with_google_fallback(timeout=5):
    """
    Use Google Speech Recognition as fallback for command recognition.
    
    Args:
        timeout: Seconds to wait for speech (default: 5)
        
    Returns:
        str: Recognized text, or None if failed
    """
    try:
        r = sr.Recognizer()
        r.energy_threshold = 4000  # Lower for better sensitivity
        
        with sr.Microphone() as source:
            logger.info("🎤 Listening for command (using Google Speech)...")
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=10)
        
        logger.info("🤖 Recognizing with Google...")
        text = r.recognize_google(audio)
        logger.info(f"✅ Recognized: {text}")
        return text.lower().strip()
        
    except sr.RequestError:
        logger.warning("⚠️ Google Speech API unavailable - check internet")
        return None
    except sr.UnknownValueError:
        logger.warning("⚠️ Could not understand audio")
        return None
    except Exception as e:
        logger.warning(f"⚠️ Speech recognition error: {e}")
        return None


def listen_for_speech_google_fallback(timeout=10):
    """
    Listen for speech and recognize using Google Speech Recognition.
    Wrapper around recognize_with_google_fallback for compatibility.
    
    Args:
        timeout: Seconds to wait for speech (default: 10)
        
    Returns:
        str: Recognized text, or None if failed
    """
    return recognize_with_google_fallback(timeout)


# -------- SMART LISTENER --------
def listen_smarty(control_flag=None):
    """
    Listen for wake words and return the command.
    Uses hybrid approach: Vosk for wake word detection + Google for command recognition.
    
    Args:
        control_flag: Dict with 'active' key to control listening loop
        
    Returns:
        str: Command text if wake word detected, None otherwise
    """
    if model is None:
        logger.error("🔴 Model not loaded - cannot listen")
        return None

    samplerate = 16000
    audio_captured["frames"] = 0

    try:
        logger.info("🟢 SMARTY listening... (say 'it')")
        
        with sd.RawInputStream(
            samplerate=samplerate,
            blocksize=4000,
            dtype='int16',
            channels=1,
            callback=callback
        ):
            rec = KaldiRecognizer(model, samplerate)
            
            silent_count = 0
            max_silent_iterations = 15  # Increased patience

            while True:
                # 🔥 Safe stop control
                if control_flag and not control_flag.get("active", True):
                    logger.info("🛑 SMARTY listener stopped by control flag")
                    break

                try:
                    data = q.get(timeout=2)  # Shorter timeout for responsiveness
                except queue.Empty:
                    silent_count += 1
                    if silent_count > max_silent_iterations:
                        logger.debug("⏱️ No audio detected - timeout")
                        silent_count = 0
                    continue
                
                silent_count = 0
                
                if not rec.AcceptWaveform(data):
                    # Partial results - check for wake word
                    try:
                        partial = json.loads(rec.PartialResult())
                        partial_text = partial.get("result", [])
                        if partial_text:
                            heard = " ".join([w.get("conf", "") for w in partial_text])
                            # Quick check for wake word in partial result
                            for wake_word in WAKE_WORDS:
                                if wake_word in heard.lower():
                                    logger.info(f"✅ Partial match: {heard}")
                    except:
                        pass
                else:
                    # Final result
                    try:
                        result = json.loads(rec.Result())
                        text = result.get("text", "").lower().strip()

                        if text:
                            logger.info(f"👤 Heard: {text}")

                            # 🔥 Check for wake word
                            if any(w in text for w in WAKE_WORDS):
                                # Extract command (remove wake word)
                                command = text
                                for w in WAKE_WORDS:
                                    command = command.replace(w, "", 1)
                                command = command.strip()

                                if command == "":
                                    # No command after wake word, use Google Speech as fallback
                                    logger.info("🎤 Waiting for command...")
                                    command = recognize_with_google_fallback()
                                    if command:
                                        logger.info(f"✅ Command recognized: {command}")
                                        return command
                                    else:
                                        return "hello"  # Default fallback
                                else:
                                    logger.info(f"✅ Command recognized: {command}")
                                    return command
                        else:
                            logger.debug("📭 Empty recognition result")
                    except json.JSONDecodeError as e:
                        logger.debug(f"JSON decode error: {e}")
                        continue

    except Exception as e:
        logger.error(f"🔴 Audio error in listen_smarty: {type(e).__name__}: {e}")
        
        if "No such device" in str(e) or "Invalid argument" in str(e):
            logger.error("   → Microphone device not found or not accessible")
            logger.error("   → Check: arecord -l")
        elif "Permission" in str(e):
            logger.error("   → Permission denied accessing microphone")
            logger.error("   → Check: sudo usermod -a -G audio $(whoami)")
        
        return None

    logger.info("🛑 SMARTY listener exited normally")
    return None