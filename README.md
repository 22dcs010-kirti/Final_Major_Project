# SMS Spam Detector (Flask)

A Flask web app for real-time and batch SMS spam detection with analytics.

## Tech Stack
- Python 3.11, Flask
- scikit-learn (model), joblib (loading)
- pandas (analytics), Chart.js (charts)
- Bootstrap 5, custom CSS, vanilla JS

## Project Structure
- `app.py` — Flask app and API routes
- `templates/index.html` — UI markup
- `static/css/style.css` — styles
- `static/js/app.js` — interactivity
- `spam_detector_model.pkl`, `vectorizer.pkl` — model assets
- `detection_history.json` — persisted history (gitignored)

## Setup (Windows PowerShell)
```powershell
cd D:\major_project
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
python app.py
```
App runs at: http://127.0.0.1:5000

If activation is blocked:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

## API Quick Tests
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/analytics" -Method GET
Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/predict" -Method POST -Body (@{message="Win a free prize!"} | ConvertTo-Json) -ContentType "application/json"
```

## Mobile Access (QR)
The app generates a QR with your LAN IP (same Wi‑Fi). If needed, set:
```powershell
$env:PUBLIC_HOST="192.168.1.23"
python app.py
```
Open from phone: `http://192.168.1.23:5000/`

## Deployment
- Use Gunicorn + reverse proxy (Nginx) for production
- Add a proper `Dockerfile` and CI/CD for team workflows

## License
MIT (add your preferred license)




