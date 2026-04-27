
import requests
KEY = "AIzaSyBlTx6Zf2bsbSDa1PesWsAdBSQLxZ3hpxY"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-lite:generateContent?key={KEY}"
r = requests.post(URL, json={"contents": [{"parts": [{"text": "hi"}]}]})
print(r.status_code)
print(r.text)
