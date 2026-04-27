import requests

payload = {
    "email": "aaryabhangare14@gmail.com",
    "items": [
        {"name": "Test Item", "price": 100, "size": "M", "image": "123.jpg"}
    ],
    "total": 100,
    "address": "123 Test St, Mumbai",
    "payment_method": "COD"
}

try:
    res = requests.post("http://127.0.0.1:8000/api/checkout", json=payload, timeout=15)
    print(f"Status: {res.status_code}")
    print(f"Response: {res.json()}")
except Exception as e:
    print(f"Error: {e}")
