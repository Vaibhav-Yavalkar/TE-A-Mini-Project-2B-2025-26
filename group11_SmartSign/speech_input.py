import speech_recognition as sr
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def listen_speech():
    """
    Listen for speech and recognize using Google Speech Recognition API.
    
    Returns:
        str: Recognized text, or None if recognition failed
    """
    r = sr.Recognizer()
    
    # Adjust sensitivity to ambient noise
    try:
        with sr.Microphone() as source:
            logger.info("🎤 Calibrating microphone...")
            r.adjust_for_ambient_noise(source, duration=1)
            
            logger.info("🎤 Listening for speech...")
            audio = r.listen(source, timeout=10, phrase_time_limit=15)
            logger.info("✅ Audio captured successfully")
    
    except sr.MicrophoneError as e:
        logger.error(f"🔴 Microphone error: {e}")
        logger.error("   → Check if microphone is connected and accessible")
        logger.error("   → Try: arecord -l  (list audio devices)")
        return None
    except sr.RequestError as e:
        logger.error(f"🔴 Microphone request error: {e}")
        return None
    except sr.UnknownValueError:
        logger.warning("⚠️ Could not understand audio - too quiet or unclear")
        return None
    except Exception as e:
        logger.error(f"🔴 Unexpected error during audio capture: {type(e).__name__}: {e}")
        return None

    # Now attempt recognition with error handling
    try:
        logger.info("🤖 Recognizing speech with Google...")
        text = r.recognize_google(audio)
        logger.info(f"✅ Recognized: {text}")
        return text
        
    except sr.UnknownValueError:
        logger.warning("⚠️ Google Speech Recognition could not understand audio")
        logger.warning("   → Try speaking more clearly")
        logger.warning("   → Reduce background noise")
        return None
        
    except sr.RequestError as e:
        logger.error(f"🔴 Google Speech API error: {e}")
        logger.error("   → Check internet connection (Google Speech API requires internet)")
        logger.error("   → API might be unreachable or rate-limited")
        return None
        
    except Exception as e:
        logger.error(f"🔴 Unexpected error during recognition: {type(e).__name__}: {e}")
        return None