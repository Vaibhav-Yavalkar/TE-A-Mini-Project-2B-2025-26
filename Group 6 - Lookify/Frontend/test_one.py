
import requests
KEY = "AIzaSyD0ZCLdfYqDs5Sxy2PkWAVIlFnqoKeDZj0"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={KEY}"
r = requests.post(URL, json={"contents": [{"parts": [{"text": "hi"}]}]})
print(r.status_code)
print(r.text)
