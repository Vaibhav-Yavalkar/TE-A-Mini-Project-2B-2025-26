# 🤖 SMARTY Voice Command Assistant - Complete Guide

## 🎯 Overview
SMARTY is now a comprehensive **AI Voice Command Assistant** that listens to your voice commands and executes them automatically. No need to say "it" before each command - just speak naturally!

---

## 🚀 Quick Start

### 1. Launch SMARTY
```bash
cd /home/mahesh/AKG
python main.py
```

### 2. Click "🎙️ Voice Assistant" Button
The system starts listening immediately

### 3. Give a Voice Command
Just speak naturally:
- "open google"
- "search python tutorials"
- "what time is it"
- "search song imagine"

### 4. Listen to Response
SMARTY speaks the response and executes the command

---

## 📋 Available Commands

### 🌐 **Web Browser Commands**

| Command | Action |
|---------|--------|
| `open google` | Opens Google.com |
| `search [query]` | Searches Google for your query |
| `open youtube` | Opens YouTube |
| `search song [name]` | Searches YouTube for a song |
| `open github` | Opens GitHub |
| `open stackoverflow` | Opens Stack Overflow |
| `open gmail` | Opens Gmail |
| `open linkedin` | Opens LinkedIn |
| `open twitter` | Opens Twitter |
| `open facebook` | Opens Facebook |
| `open reddit` | Opens Reddit |
| `close browser` | Closes the browser |

### 📚 **Information Commands**

| Command | Action |
|---------|--------|
| `what time is it` | Shows current time |
| `what date is it` | Shows today's date |
| `weather` | Weather information (requires API) |
| `system info` | System information |
| `python version` | Shows Python version |
| `docker status` | Checks if Docker is running |

### 🔍 **Search Commands**

| Command | Action |
|---------|--------|
| `search [topic]` | Google search |
| `wikipedia [topic]` | Wikipedia search |
| `tell me about [topic]` | Wikipedia search |
| `who is [person]` | Wikipedia search |
| `what is [thing]` | Wikipedia search |

### 🧮 **Calculator**

| Command | Action |
|---------|--------|
| `10 plus 5` | Addition: 10 + 5 |
| `20 minus 8` | Subtraction: 20 - 8 |
| `5 times 3` | Multiplication: 5 × 3 |
| `20 divide 4` | Division: 20 ÷ 4 |

### ❓ **Help**

| Command | Action |
|---------|--------|
| `help` | Shows all available commands |

---

## 🎤 Usage Examples

### Example 1: Search for Information
```
You: "search artificial intelligence"
SMARTY: "Searching Google for artificial intelligence..."
→ Opens Google with search results
```

### Example 2: Find and Play Music
```
You: "search song shape of you"
SMARTY: "Searching YouTube for shape of you..."
→ Opens YouTube with search results
```

### Example 3: Check Time
```
You: "what time is it"
SMARTY: "Current time is 14:30:45"
→ Speaks the current time
```

### Example 4: Get System Info
```
You: "system info"
SMARTY: "System: Linux ..."
→ Shows system information
```

### Example 5: Developer Tools
```
You: "open github"
SMARTY: "Opening GitHub..."
→ Opens GitHub.com
```

---

## 🎛️ Modes

### Mode 1: Voice Assistant (Default)
- **How to Use**: Click "🎙️ Voice Assistant"
- **Features**: 
  - Always listening
  - Executes commands automatically
  - Speaks responses
- **Stop**: Click "🛑 Stop" button

### Mode 2: Speech Input (Manual)
- **How to Use**: Click "🎤 Speech Input"
- **Features**:
  - Listen once and process
  - Can use AI responses
  - Single command per click

### Mode 3: Sign Language
- **How to Use**: Click "✋ Sign Input"
- **Features**:
  - Recognize sign language gestures
  - AI-powered interpretation
  - Camera required

---

## 💡 Pro Tips

### 1. **Speak Naturally**
- Don't rush or mumble
- SMARTY understands natural speech
- Pause slightly between commands

### 2. **Combine Commands**
- "search python machine learning"
- "search song imagine dragons"
- "tell me about artificial intelligence"

### 3. **Keyboard Alternative**
Run in console mode for typing commands:
```bash
python main.py --console
```

### 4. **Check System Health**
Before using voice commands:
```bash
python diagnostic.py
```

### 5. **Clear Log Output**
Click "🧹 Clear" to clean the output window

---

## ⚠️ Troubleshooting

### Problem: "Not Recognizing Voices"
**Solution:**
1. Speak slower and clearer
2. Check microphone: `python diagnostic.py`
3. Ensure no background noise
4. Test with simple commands first

### Problem: "Browser Not Opening"
**Solution:**
1. Ensure internet connection
2. Browser might be blocked by firewall
3. Try manual command in console mode

### Problem: "No Sound Output"
**Solution:**
1. Check speaker volume
2. Verify speakers are connected
3. Run: `python diagnostic.py`
4. Check system audio settings

### Problem: "Timeout Error"
**Solution:**
1. Speak louder and clearer
2. Increase timeout in smarty_listener.py (line ~80)
3. Reduce background noise
4. Test microphone with: `python diagnostic.py`

---

## 🔧 Configuration

### Change Wake Behavior
Edit `smarty_listener.py`:
```python
WAKE_WORDS = ["it"]  # Change to your word
ALWAYS_ON_MODE = True  # Always listen without wake word
```

### Adjust Listening Timeout
Edit `smarty_listener.py` (line ~80):
```python
listen_for_speech_google_fallback(timeout=10)  # 10 seconds
```

### Add Custom Commands
Edit `voice_command_processor.py`:
```python
def _build_command_map(self) -> Dict:
    return {
        'your_command': {
            'patterns': ['your pattern'],
            'action': self.your_function,
            'description': 'Your description'
        }
    }
```

---

## 📊 System Requirements

✅ **Minimum Requirements:**
- Python 3.8+
- Microphone
- Speakers
- Internet connection (for web commands)

✅ **Recommended:**
- Good quality microphone
- Quiet environment
- Stable internet
- Modern browser (Chrome/Firefox)

---

## 🎓 Learning Path

1. **Start Simple**: Use basic commands like "what time is it"
2. **Try Web Search**: "search python"
3. **Explore Sites**: "open github"
4. **Music Search**: "search song imagine"
5. **Advanced**: Combine commands naturally

---

## 🚨 Important Notes

1. **Your Microphone Must Work**
   - Test with: `python diagnostic.py`
   - Ensure mic has permissions

2. **Internet Required**
   - For web commands (opening URLs, searching)
   - Google Speech Recognition API

3. **Audio Will Play**
   - SMARTY speaks every response
   - Ensure speakers are on

4. **Always Online**
   - Voice Assistant continuously listens
   - Stop with "🛑 Stop" button
   - Can also say "exit" to quit

---

## 📝 Logging

View debug logs:
```bash
tail -f /tmp/smarty.log
tail -f /tmp/smarty_assistant.log
```

---

## 🎉 You're Ready!

Now you have a fully functional AI voice command assistant! 

**Start by:**
1. Clicking "🎙️ Voice Assistant"
2. Saying a simple command like "open google"
3. Watch SMARTY execute your commands!

Enjoy! 🚀
