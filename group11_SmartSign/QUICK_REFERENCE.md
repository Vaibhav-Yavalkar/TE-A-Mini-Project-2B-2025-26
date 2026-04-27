# 🎙️ SMARTY Voice Assistant - Quick Reference Card

## 🚀 Quick Start
```bash
python main.py              # Start GUI
python main.py --console    # Start Console Mode
python diagnostic.py         # Check system
python test_voice_commands.py # Test commands
```

---

## 📋 Most Popular Commands

### 🌐 **Web/Search** (Say These)
```
open google
search [topic]
search song [name]
open youtube
open github
```

### ⏰ **Information**
```
what time is it
what date is it
system info
python version
```

### 🎬 **Social Media**
```
open twitter
open facebook
open linkedin
```

### 🧮 **Math**
```
calculate 10 plus 5
20 minus 8
5 times 3
```

---

## 🎮 GUI Buttons

| Button | What It Does |
|--------|-------------|
| 🎙️ Voice Assistant | Start listening for commands |
| 🎤 Speech Input | Say one command, process with AI |
| ✋ Sign Input | Show gesture to camera |
| 🛑 Stop | Stop listening |
| 🧹 Clear | Clear output text |
| ❓ Help | Show all commands |

---

## 🔧 Configuration Files

| File | What To Edit |
|------|-------------|
| `smarty_listener.py` line 16 | Change wake word |
| `smarty_listener.py` line 80 | Change timeout (3-10 sec) |
| `voice_command_processor.py` line 30 | Add new commands |

---

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| No voice recognition | Run: `python diagnostic.py` |
| Slow responses | Check internet connection |
| No TTS (no sound) | Check speaker volume and settings |
| Commands not recognized | Speak slower and clearer |
| Timeout errors | Increase timeout or speak faster |

---

## 📝 Command Categories (50+ Total)

```
🌐 Web Browser (15):   Google, YouTube, social media, dev sites
📊 Information (6):     Time, date, weather, system info
🔍 Search (5):         Google, Wikipedia, YouTube music search
🧮 Calculator (4):      Math operations
💻 System (3):         Python, Docker, system info
👨‍💻 Developer (3):      GitHub, Stack Overflow, etc
❓ Help (1):           Help command
```

---

## 🎯 Example Usage

### Before (Old Way)
```
❌ Click button
❌ Wait for prompt
❌ Say multiple steps
```

### Now (New Way)
```
✅ Click "Voice Assistant"
✅ Say "search python"
✅ Browser opens, TTS speaks response
✅ Automatically listening for next command
```

---

## 📂 Key Files

```
main.py ........................ Main entry point
gui.py ......................... GUI interface
voice_command_processor.py ..... Command engine ⭐
smarty_listener.py ............ Speech recognition
tts_model.py .................. Text-to-speech
VOICE_ASSISTANT_GUIDE.md ...... Detailed guide
```

---

## 🎓 Pro Tips

✅ Speak naturally (no special format needed)
✅ "search python" will Google it automatically
✅ Microphone must work (check with diagnostic)
✅ Internet needed for web commands
✅ Console mode useful for testing without mic

---

## 🎬 Run Right Now

```bash
cd /home/mahesh/AKG
python main.py
# Then click "🎙️ Voice Assistant" button
# Say: "open google"
# Done! ✅
```

---

## 📞 Help Resources

```bash
cat VOICE_ASSISTANT_GUIDE.md              # Full guide
python diagnostic.py                       # System check
tail -f /tmp/smarty_assistant.log         # Debug logs
python test_voice_commands.py             # Test suite
python main.py --console                  # Text mode
```

---

## ✨ Key Features

✅ 50+ voice commands
✅ Web automation
✅ Natural language processing
✅ Text-to-speech responses
✅ No wake word needed (always listening)
✅ Works offline (partially)
✅ Easy to extend with new commands

---

**Ready to try it? Run: `python main.py` 🚀**
