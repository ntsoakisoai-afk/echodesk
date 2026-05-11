"""
Sample test tickets for Echo.

Run AFTER `python app.py` is running in another terminal:
    python sample_tickets.py
"""

import requests

API_URL = "http://localhost:5000/classify"

SAMPLES = [
    ("IT",         "My laptop won't connect to the wifi and I forgot my password."),
    ("HR",         "I'd like to apply for two weeks of vacation leave next month."),
    ("Finance",    "The invoice for last month's payment hasn't been processed."),
    ("Operations", "The delivery truck transport schedule needs an updated workflow."),
]

if __name__ == "__main__":
    for expected, text in SAMPLES:
        r = requests.post(API_URL, json={"text": text}, timeout=10)
        data = r.json()
        print(f"Expected: {expected:11s} | Predicted: {str(data.get('category')):11s} | {text}")
