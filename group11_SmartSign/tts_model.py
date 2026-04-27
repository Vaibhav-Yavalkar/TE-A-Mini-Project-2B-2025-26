import pyttsx3
import threading
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

engine = pyttsx3.init()
engine.setProperty('rate', 170)

def speak(text):
    """
    Speak the given text using text-to-speech.
    
    Args:
        text: String to speak
    """
    def run():
        try:
            logger.info(f"🔊 Speaking: {text}")
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            logger.error(f"Error in text-to-speech: {e}")

    threading.Thread(target=run, daemon=True).start()


# Alias for compatibility
def speak_text(text):
    """
    Speak the given text using text-to-speech.
    Alias for speak() for compatibility.
    
    Args:
        text: String to speak
    """
    return speak(text)