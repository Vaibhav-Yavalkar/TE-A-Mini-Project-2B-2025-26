import requests
import json

try:
    url = "http://127.0.0.1:8000/api/init_checkout"
    payload = {"cart": [{"name": "test", "price": 100, "size": "M"}]}
    print(f"Connecting to {url}...")
    res = requests.post(url, json=payload, timeout=5)
    print(f"Status Code: {res.status_code}")
    print(f"Response: {res.json()}")
except Exception as e:
    print(f"Error: {e}")
