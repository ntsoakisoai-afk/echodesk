"""
Echo — AI Support Ticket Classifier (Flask backend)

What this file does:
  1. Accepts a support request from the frontend (POST /classify).
  2. Uses simple keyword rules to predict the department
     (HR / IT / Finance / Operations).
  3. Saves the ticket + predicted category + timestamp to Firebase Firestore,
     and returns recent tickets to the frontend (GET /tickets).

Beginner notes:
  - Flask is a tiny Python web framework. @app.route(...) defines an endpoint.
  - flask-cors lets the browser call this API from a different origin.
  - firebase-admin is the official Firebase server SDK. It needs a service
    account key file (serviceAccountKey.json) downloaded from the Firebase
    console: Project Settings -> Service accounts -> Generate new private key.
"""

import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from flask_cors import CORS

# ---------------------------------------------------------------------------
# Firebase setup
# ---------------------------------------------------------------------------
# If serviceAccountKey.json is missing, the app still runs but tickets
# won't be persisted. This makes it easy to try things out first.

firestore_db = None
try:
    import firebase_admin
    from firebase_admin import credentials, firestore

    key_path = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")
    if os.path.exists(key_path):
        cred = credentials.Certificate(key_path)
        firebase_admin.initialize_app(cred)
        firestore_db = firestore.client()
        print("[Echo] Firebase connected.")
    else:
        print("[Echo] serviceAccountKey.json not found — running without Firestore.")
except Exception as e:
    print(f"[Echo] Firebase init failed: {e}")


# ---------------------------------------------------------------------------
# Classification logic
# ---------------------------------------------------------------------------
# Each department has a list of keywords. We lowercase the ticket text and
# count how many keywords match per department. The department with the most
# matches wins. If nothing matches, we return "General".

KEYWORDS = {
    "IT":         ["password", "wifi", "network", "laptop", "computer", "email"],
    "HR":         ["leave", "salary", "payslip", "employee", "vacation"],
    "Finance":    ["invoice", "payment", "budget", "transaction"],
    "Operations": ["delivery", "logistics", "workflow", "transport"],
}


def classify_ticket(text: str) -> str:
    """Return the predicted department for a piece of ticket text."""
    text_lower = text.lower()
    scores = {dept: 0 for dept in KEYWORDS}

    for dept, words in KEYWORDS.items():
        for word in words:
            if word in text_lower:
                scores[dept] += 1

    best_dept = max(scores, key=scores.get)
    if scores[best_dept] == 0:
        return "General"
    return best_dept


# ---------------------------------------------------------------------------
# Flask app
# ---------------------------------------------------------------------------
app = Flask(__name__)
CORS(app)  # allow requests from the frontend in development


@app.route("/", methods=["GET"])
def health():
    return jsonify({"service": "Echo", "status": "ok"})


@app.route("/classify", methods=["POST"])
def classify():
    """Classify a support request and save it to Firestore."""
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()

    if not text:
        return jsonify({"error": "Please provide a non-empty 'text' field."}), 400

    category = classify_ticket(text)
    timestamp = datetime.now(timezone.utc).isoformat()

    ticket = {
        "text": text,
        "category": category,
        "timestamp": timestamp,
    }

    # Save to Firestore if connected
    if firestore_db is not None:
        try:
            firestore_db.collection("tickets").add(ticket)
        except Exception as e:
            print(f"[Echo] Failed to save ticket: {e}")

    return jsonify(ticket)


@app.route("/tickets", methods=["GET"])
def tickets():
    """Return the most recent tickets (max 20)."""
    if firestore_db is None:
        return jsonify({"tickets": []})

    try:
        from firebase_admin import firestore
        docs = (
            firestore_db.collection("tickets")
            .order_by("timestamp", direction=firestore.Query.DESCENDING)
            .limit(20)
            .stream()
        )
        result = [doc.to_dict() for doc in docs]
        return jsonify({"tickets": result})
    except Exception as e:
        print(f"[Echo] Failed to fetch tickets: {e}")
        return jsonify({"tickets": []})


if __name__ == "__main__":
    # Run the dev server. In production use gunicorn or similar.
    app.run(host="0.0.0.0", port=5000, debug=True)
