import webbrowser
import os
import platform
import subprocess
import time
import requests
import random
import datetime
from ai_assistant import process_ai


class VoiceCommandProcessor:
    def __init__(self, close_camera_callback=None, close_smarty_callback=None):
        self.close_camera_callback = close_camera_callback
        self.close_smarty_callback = close_smarty_callback

    # ================= AI =================
    def ask_ai(self, question):
        """
        Use ChatGPT API to answer questions
        Falls back to local AI if ChatGPT fails
        """
        try:
            # Use ChatGPT API via process_ai
            response = process_ai(question)
            return response
        except Exception as e:
            print(f"ChatGPT API error: {e}")
            # Fallback to local AI
            return self.local_ai_fallback(question)

    # ================= LOCAL AI =================
    def local_ai_fallback(self, text):
        text = text.lower()

        if "joke" in text:
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs.",
                "Why did the computer catch a cold? Because it left its Windows open.",
                "Why do Python developers wear glasses? Because they can't C."
            ]
            return random.choice(jokes)

        if "who are you" in text or "your name" in text:
            return "I am Smarty, your AI assistant."

        if "what is ai" in text:
            return "Artificial Intelligence is the simulation of human intelligence in machines."

        if "time" in text:
            return f"The time is {datetime.datetime.now().strftime('%H:%M:%S')}"

        return "I'm learning. Connect me to the internet for better answers."

    # ================= OPEN APP =================
    def open_app(self, app_name):
        try:
            if platform.system() == "Linux":
                apps = {
                    "vscode": "code",
                    "chrome": "google-chrome",
                    "firefox": "firefox",
                    "terminal": "gnome-terminal",
                    "files": "xdg-open ~"
                }

                cmd = apps.get(app_name)
                if cmd:
                    return os.system(cmd) == 0

            return False
        except Exception as e:
            print(e)
            return False

    # ================= CLOSE APP =================
    def close_app(self, app_name):
        try:
            if platform.system() == "Linux":
                os.system(f"pkill -9 -f {app_name}")
            return True
        except:
            return False

    # ================= SCREENSHOT =================
    def take_screenshot(self):
        try:
            import pyautogui

            filename = f"screenshot_{int(time.time())}.png"
            path = os.path.join(os.path.expanduser("~"), filename)

            img = pyautogui.screenshot()
            img.save(path)

            return True, f"Screenshot saved at {path}"
        except Exception as e:
            return False, f"Screenshot failed: {e}"

    # ================= CLOSE BROWSER (FIXED) =================
    def close_browser(self):
        try:
            if platform.system() == "Linux":
                os.system("pkill -9 -f chrome")
                os.system("pkill -9 -f chromium")
                os.system("pkill -9 -f google-chrome")
                os.system("pkill -9 -f brave")
                os.system("pkill -9 -f firefox")
                os.system("killall -9 chrome chromium google-chrome brave firefox")

            elif platform.system() == "Windows":
                os.system("taskkill /f /im chrome.exe")
                os.system("taskkill /f /im msedge.exe")
                os.system("taskkill /f /im firefox.exe")

            return True
        except Exception as e:
            print(f"Error closing browser: {e}")
            return False

    # ================= MAIN =================
    def process_command(self, text):
        if not text:
            return False, "No command"

        text = text.lower().strip()
        # Normalize underscore to space for gesture recognition (e.g., "open_google" -> "open google")
        text = text.replace("_", " ")

        # ===== CLOSE ALL =====
        if "close" in text and "all" in text:
            self.close_browser()

            if self.close_camera_callback:
                self.close_camera_callback()

            if self.close_smarty_callback:
                self.close_smarty_callback()

            return True, "Closed everything"

        # ===== OPEN APPS =====
        if "open" in text:

            if any(x in text for x in ["vscode", "vs code", "visual studio"]):
                return True, "Opening VS Code" if self.open_app("vscode") else "VS Code not found"

            if any(x in text for x in ["chrome", "browser"]):
                return True, "Opening Chrome" if self.open_app("chrome") else "Chrome not found"

            if "terminal" in text:
                return True, "Opening terminal" if self.open_app("terminal") else "Terminal not found"

            if any(x in text for x in ["files", "file manager", "folder"]):
                return True, "Opening file manager" if self.open_app("files") else "Cannot open files"

        # ===== CLOSE APPS =====
        if "close" in text:
            if "chrome" in text:
                self.close_app("chrome")
                return True, "Closing Chrome"

            if "vscode" in text:
                self.close_app("code")
                return True, "Closing VS Code"

        # ===== FOLDER =====
        if "downloads" in text:
            subprocess.Popen(["xdg-open", os.path.expanduser("~/Downloads")])
            return True, "Opening Downloads"

        # ===== SCREENSHOT =====
        if "screenshot" in text:
            return self.take_screenshot()

        # ===== WEB =====
        if "open google" in text:
            webbrowser.open("https://google.com")
            return True, "Opening Google"

        if "open youtube" in text:
            webbrowser.open("https://youtube.com")
            return True, "Opening YouTube"

        if "open github" in text:
            webbrowser.open("https://github.com")
            return True, "Opening GitHub"

        if "search" in text:
            query = text.replace("search", "")
            webbrowser.open(f"https://google.com/search?q={query}")
            return True, f"Searching {query}"

        # ===== AI ONLY FOR AI-RELATED QUESTIONS =====
        ai_keywords = ["joke", "question", "what is", "who is", "how", "why", "tell me", "explain", "ai", "time"]
        if any(keyword in text for keyword in ai_keywords):
            return True, self.ask_ai(text)
        
        # Unrecognized command
        return True, "Sorry, I didn't understand that command."