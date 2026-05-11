# Echo — AI Support Ticket Classifier

Full-stack prototype: **Flask + Firebase Firestore + HTML/CSS/JS**.

## Structure
```
echo/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── sample_tickets.py
│   └── serviceAccountKey.json   (you provide)
└── frontend/
    ├── index.html
    ├── style.css
    └── script.js
```

## 1. Firebase setup
1. Create a project at https://console.firebase.google.com/
2. Build → Firestore Database → Create database (test mode for dev).
3. Project Settings → Service accounts → Generate new private key.
4. Save the file as `backend/serviceAccountKey.json`.

## 2. Run the backend
```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Runs at http://localhost:5000

## 3. Run the frontend
Open `frontend/index.html` in your browser (or use VS Code Live Server).

## 4. Test with sample tickets
With the backend running:
```bash
python backend/sample_tickets.py
```

## Classification rules
| Department | Keywords |
|---|---|
| IT | password, wifi, network, laptop, computer, email |
| HR | leave, salary, payslip, employee, vacation |
| Finance | invoice, payment, budget, transaction |
| Operations | delivery, logistics, workflow, transport |

If no keyword matches → **General**.

## Stored in Firestore (`tickets` collection)
- `text` — original request
- `category` — predicted department
- `timestamp` — ISO 8601 UTC
