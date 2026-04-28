"""
SMARTSIGN: Sign And Speech Based AI Assistant
Listens continuously for voice commands and executes them
"""

import logging
import threading
import json
from queue import Queue
from voice_command_processor import VoiceCommandProcessor
from smarty_listener import listen_for_speech_google_fallback
from tts_model import speak_text
from gui import start_gui

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/smartsign_assistant.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class VoiceAssistant:
    """Main voice assistant that listens to commands and executes them"""
    
    def __init__(self, callback=None):
        """
        Initialize the voice assistant
        
        Args:
            callback: Function to call when command is processed (for GUI updates)
        """
        self.processor = VoiceCommandProcessor()
        self.listening = False
        self.callback = callback
        self.command_queue = Queue()
        
    def listen_and_process_loop(self):
        """Main loop that listens for commands and processes them"""
        self.listening = True
        logger.info("🎤 Voice Assistant started - listening for commands...")
        
        if self.callback:
            self.callback("status", "Listening for commands... Say 'It' or directly give a command")
        
        while self.listening:
            try:
                # Listen for speech with timeout
                logger.info("🎙️ Waiting for speech input...")
                command = listen_for_speech_google_fallback(timeout=10)
                
                if not command or command.lower() in ["sorry i didn't understand that", ""]:
                    if self.callback:
                        self.callback("status", "Didn't catch that, listening again...")
                    continue
                
                logger.info(f"📝 Recognized command: {command}")
                
                if self.callback:
                    self.callback("status", f"Processing: {command}")
                
                # Process the command
                success, response = self.processor.process_command(command)
                
                logger.info(f"✅ Response: {response}")
                
                # Speak the response
                speak_text(response)
                
                if self.callback:
                    self.callback("status", response)
                    self.callback("command", command)
                
            except KeyboardInterrupt:
                logger.info("👋 Shutting down...")
                break
            except Exception as e:
                error_msg = f"Error: {str(e)}"
                logger.error(error_msg)
                if self.callback:
                    self.callback("status", error_msg)
                    
    def stop(self):
        """Stop the assistant"""
        self.listening = False
        logger.info("Assistant stopped")


def run_console_mode():
    """Run SMARTSIGN in console mode"""
    print("\n" + "="*60)
    print("🤖 SMARTSIGN: Sign And Speech Based AI Assistant")
    print("="*60)
    print("\nType 'help' to see available commands")
    print("Type 'quit' to exit\n")
    
    assistant = VoiceAssistant()
    
    # Start listening in a separate thread
    listen_thread = threading.Thread(
        target=assistant.listen_and_process_loop,
        daemon=True
    )
    listen_thread.start()
    
    try:
        while True:
            user_input = input("\n🎯 You can also type commands: ").strip()
            
            if user_input.lower() == 'quit':
                print("Goodbye!")
                assistant.stop()
                break
            
            if user_input.lower() == 'help':
                print("\n" + assistant.processor.show_help())
                continue
            
            if user_input:
                success, response = assistant.processor.process_command(user_input)
                print(f"✅ {response}")
                
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
        assistant.stop()


if __name__ == "__main__":
    import sys
    
    # Check if running in GUI mode
    if len(sys.argv) > 1 and sys.argv[1] == '--console':
        run_console_mode()
    else:
        # Start GUI with voice assistant integration
        start_gui()
