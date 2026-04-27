
import requests
import json

KEY = "AIzaSyD0ZCLdfYqDs5Sxy2PkWAVIlFnqoKeDZj0"
models = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-pro"]

for model in models:
    print(f"Testing {model}...")
    URL = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={KEY}"
    response = requests.post(URL, 
        headers={"Content-Type": "application/json"}, 
        json={"contents": [{"parts": [{"text": "hi"}]}]}
    )
    if response.status_code == 200:
        print(f"SUCCESS with {model}!")
        break
    else:
        print(f"FAILED {model} with Status {response.status_code}")
        print(response.text)
