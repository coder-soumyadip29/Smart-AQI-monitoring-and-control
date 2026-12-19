# Step 1 - Firebase Setup Checklist

## A. Create the project
1. Go to https://console.firebase.google.com and sign in with Google.
2. **Add project** -> name it e.g. `aqi-twin` -> disable Google Analytics -> Create.

## B. Create the Realtime Database
1. Left menu: **Build -> Realtime Database -> Create Database**.
2. Pick the location closest to you (e.g. Singapore `asia-southeast1`).
3. Choose **Start in test mode** -> Enable.
4. Copy the database URL shown at the top (looks like
   `https://aqi-twin-default-rtdb.asia-southeast1.firebasedatabase.app`). You need it twice.
5. **Rules** tab -> paste the content of `firebase/database.rules.json` -> **Publish**.
   (This is open to everyone - fine for a demo. Tighten later.)

## C. Service account key (for Python)
1. Gear icon -> **Project settings -> Service accounts**.
2. **Generate new private key** -> download the JSON.
3. Rename it `firebase-adminsdk.json` and put it in `backend/secrets/`.
4. NEVER upload it to GitHub (the `.gitignore` already blocks it).

## D. Web app config (for React, used in Step 4)
1. Project settings -> General -> **Your apps** -> click the `</>` Web icon.
2. Register app (skip hosting) -> copy the `firebaseConfig` values into `frontend/.env` later.

## E. Connect Python
```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate        Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
# edit .env and paste your FIREBASE_DB_URL
python seed_database.py
```
**Test:** Firebase console -> Realtime Database -> Data. You should see `nodes`, `control`, `system`.
