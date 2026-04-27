
import requests
import json

body = {"contents": [{"parts": [{"text": "hi"}]}]}
headers = {"Content-Type": "application/json"}

models = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-pro-latest"]

for model in models:
    print(f"Testing {model}...")
    URL = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key=AIzaSyBlTx6Zf2bsbSDa1PesWsAdBSQLxZ3hpxY"

    try:
        response = requests.post(URL, headers=headers, json=body)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"SUCCESS with {model}!")
            print(json.dumps(response.json(), indent=2))
            break
        else:
            print(response.text)
    except Exception as e:
        print(f"Error: {e}")

