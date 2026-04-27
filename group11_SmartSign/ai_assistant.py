"""
AI assistant using Ollama for local LLM inference (no API keys needed)
"""
import requests
import json

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "mistral"

chat_history = []

def process_ai(text):
    """Process user input using Ollama local LLM"""
    if not text:
        return "I didn't hear anything."
    
    try:
        # Try to use Ollama
        response = requests.post(
            OLLAMA_API_URL,
            json={
                "model": MODEL_NAME,
                "prompt": text,
                "stream": False,
                "temperature": 0.7
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "No response generated").strip()
        else:
            return f"Error getting response: {response.status_code}"
    
    except requests.exceptions.ConnectionError:
        return "⚠️ Ollama server is not running. Please start it with: ollama serve"
    except requests.exceptions.Timeout:
        return "⚠️ Ollama request timed out. The model might still be loading."
    except Exception as e:
        return f"⚠️ Error: {str(e)}"