from flask import Flask, render_template, request, jsonify, send_file
import joblib
import pandas as pd
import plotly.graph_objs as go
import plotly.utils
import json
import qrcode
import io
import base64
from datetime import datetime
import os
import socket
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

app = Flask(__name__)

# Load standard model (default)
model = None
vectorizer = None
model_type = "standard"

# Try to load mobile model first (if available), fallback to standard
try:
    if os.path.exists("spam_detector_model_mobile.pkl") and \
       os.path.exists("vectorizer_mobile.pkl") and \
       os.path.exists("feature_selector_mobile.pkl"):
        from sklearn.feature_selection import SelectKBest
        model = joblib.load("spam_detector_model_mobile.pkl")
        vectorizer = joblib.load("vectorizer_mobile.pkl")
        selector = joblib.load("feature_selector_mobile.pkl")
        model_type = "mobile"
        print("Mobile lightweight model loaded successfully!")
    else:
        model = joblib.load("spam_detector_model.pkl")
        vectorizer = joblib.load("vectorizer.pkl")
        selector = None
        model_type = "standard"
        print("Standard model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None
    vectorizer = None
    selector = None
detection_history = []
thresholds_by_user = {}
feedback_items = []

BASE_DIR = os.path.dirname(__file__)
HISTORY_FILE = os.path.join(BASE_DIR, 'detection_history.json')
THRESHOLDS_FILE = os.path.join(BASE_DIR, 'thresholds.json')
FEEDBACK_FILE = os.path.join(BASE_DIR, 'feedback.json')
EVAL_FILE = os.path.join(BASE_DIR, 'test_data.csv')
MAX_HISTORY_ITEMS = 1000

def load_detection_history():
    """Load detection history from disk if available."""
    global detection_history
    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Basic validation
                if isinstance(data, list):
                    detection_history = data[-MAX_HISTORY_ITEMS:]
    except Exception as e:
        print(f"⚠️ Failed to load detection history: {e}")

def load_thresholds_and_feedback():
    """Load per-user thresholds and feedback from disk (best-effort)."""
    global thresholds_by_user, feedback_items
    try:
        if os.path.exists(THRESHOLDS_FILE):
            with open(THRESHOLDS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    thresholds_by_user = data
    except Exception as e:
        print(f"⚠️ Failed to load thresholds: {e}")
    try:
        if os.path.exists(FEEDBACK_FILE):
            with open(FEEDBACK_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    feedback_items = data
    except Exception as e:
        print(f"⚠️ Failed to load feedback: {e}")

def save_detection_history():
    """Persist detection history to disk, keeping only the most recent items."""
    try:
        # Ensure directory exists (if user changes path to a folder later)
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
        # Trim to max
        trimmed = detection_history[-MAX_HISTORY_ITEMS:]
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(trimmed, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"⚠️ Failed to save detection history: {e}")

# Load history at startup
load_detection_history()
load_thresholds_and_feedback()

def predict_spam(message):
    """Predict if a message is spam or ham"""
    if model is None or vectorizer is None:
        return {"prediction": "Error", "confidence": 0, "error": "Model not loaded"}
    
    try:
        # Transform the message
        X = vectorizer.transform([message])
        
        # Apply feature selector if using mobile model
        if selector is not None:
            X = selector.transform(X)
        
        # Get prediction and probability
        prediction = model.predict(X)[0]
        probabilities = model.predict_proba(X)[0]
        
        # Get confidence score
        confidence = max(probabilities) * 100
        
        result = {
            "prediction": "Spam" if prediction == 1 else "Ham",
            "confidence": round(confidence, 2),
            "spam_probability": round(probabilities[1] * 100, 2),
            "ham_probability": round(probabilities[0] * 100, 2)
        }
        
        # Store in history
        detection_history.append({
            "message": message,
            "prediction": result["prediction"],
            "confidence": result["confidence"],
            "timestamp": datetime.now().isoformat()
        })
        # Persist history (trim if necessary)
        if len(detection_history) > MAX_HISTORY_ITEMS:
            del detection_history[0:len(detection_history) - MAX_HISTORY_ITEMS]
        save_detection_history()
        
        return result
        
    except Exception as e:
        return {"prediction": "Error", "confidence": 0, "error": str(e)}

def analyze_message_features(message):
    """Analyze message features for detailed breakdown"""
    features = {
        "length": len(message),
        "word_count": len(message.split()),
        "uppercase_ratio": sum(1 for c in message if c.isupper()) / len(message) if message else 0,
        "digit_count": sum(1 for c in message if c.isdigit()),
        "special_char_count": sum(1 for c in message if not c.isalnum() and not c.isspace()),
        "has_url": any(word.startswith(('http://', 'https://', 'www.')) for word in message.split()),
        "has_phone": any(char.isdigit() for char in message) and len([c for c in message if c.isdigit()]) >= 10,
        "exclamation_count": message.count('!'),
        "question_count": message.count('?'),
        "spam_keywords": ['free', 'win', 'congratulations', 'urgent', 'click', 'limited', 'offer', 'deal', 'discount', 'prize', 'winner', 'cash', 'money', 'gift', 'card']
    }
    
    # Check for spam keywords
    spam_keywords_found = [word for word in features["spam_keywords"] if word.lower() in message.lower()]
    features["spam_keywords_found"] = spam_keywords_found
    features["spam_keyword_count"] = len(spam_keywords_found)
    
    return features

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.get_json()
    message = data.get('message', '')
    user_id = data.get('user_id')
    # Optional explicit threshold to override saved value
    explicit_threshold = data.get('threshold')
    
    if not message.strip():
        return jsonify({"error": "Message cannot be empty"}), 400
    
    # Get prediction
    prediction_result = predict_spam(message)

    # Apply per-user threshold if available
    threshold = None
    try:
        if isinstance(explicit_threshold, (int, float)):
            threshold = float(explicit_threshold)
        elif user_id and user_id in thresholds_by_user:
            threshold = float(thresholds_by_user[user_id])
    except Exception:
        threshold = None

    decision = None
    needs_review = False
    if threshold is not None:
        spam_prob = prediction_result.get('spam_probability', 0.0)
        decision = 'block' if spam_prob >= threshold else 'allow'
        # Flag low-confidence band (+/- 10%) around threshold for review
        band = 10.0
        if abs(spam_prob - threshold) <= band:
            needs_review = True
    
    # Get detailed analysis
    analysis = analyze_message_features(message)
    
    return jsonify({
        "prediction": prediction_result,
        "analysis": analysis,
        "threshold": threshold,
        "decision": decision,
        "needs_review": needs_review
    })

@app.route('/api/batch-predict', methods=['POST'])
def api_batch_predict():
    data = request.get_json()
    messages = data.get('messages', [])
    
    if not messages:
        return jsonify({"error": "No messages provided"}), 400
    
    results = []
    for message in messages:
        prediction_result = predict_spam(message)
        analysis = analyze_message_features(message)
        results.append({
            "message": message,
            "prediction": prediction_result,
            "analysis": analysis
        })
    
    return jsonify({"results": results})

@app.route('/api/analytics')
def api_analytics():
    if not detection_history:
        return jsonify({
            "total_detections": 0,
            "spam_count": 0,
            "ham_count": 0,
            "spam_percentage": 0,
            "avg_confidence": 0,
            "hourly_distribution": [],
            "daily_distribution": [],
            "confidence_distribution": {}
        })
    
    df = pd.DataFrame(detection_history)
    
    # Basic statistics
    total_detections = len(df)
    spam_count = len(df[df['prediction'] == 'Spam'])
    ham_count = len(df[df['prediction'] == 'Ham'])
    avg_confidence = df['confidence'].mean()
    
    # Time-based analysis
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['hour'] = df['timestamp'].dt.hour
    df['date'] = df['timestamp'].dt.date
    
    # Hourly distribution
    hourly_data = df.groupby('hour').size().reset_index(name='count')
    
    # Daily distribution
    daily_data = df.groupby('date').size().reset_index(name='count')
    
    # Confidence distribution
    confidence_ranges = pd.cut(df['confidence'], bins=5, labels=['0-20%', '20-40%', '40-60%', '60-80%', '80-100%'])
    confidence_dist = confidence_ranges.value_counts().to_dict()
    
    return jsonify({
        "total_detections": total_detections,
        "spam_count": spam_count,
        "ham_count": ham_count,
        "spam_percentage": round((spam_count / total_detections) * 100, 2),
        "avg_confidence": round(avg_confidence, 2),
        "hourly_distribution": hourly_data.to_dict('records'),
        "daily_distribution": daily_data.to_dict('records'),
        "confidence_distribution": confidence_dist
    })

@app.route('/api/history', methods=['GET'])
def api_history():
    """Return recent detection history (most recent first)."""
    if not detection_history:
        return jsonify({"results": []})
    # Return reversed for most recent first
    return jsonify({"results": list(reversed(detection_history[-MAX_HISTORY_ITEMS:]))})

@app.route('/api/clear-history', methods=['POST'])
def api_clear_history():
    """Clear detection history from memory and disk."""
    global detection_history
    detection_history = []
    try:
        if os.path.exists(HISTORY_FILE):
            os.remove(HISTORY_FILE)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "ok"})

@app.route('/api/qr-code')
def generate_qr_code():
    """Generate QR code for mobile access.

    Uses LAN IP so that mobile devices on the same network can reach the server.
    If an environment variable PUBLIC_HOST is set, it takes precedence.
    """
    # Determine base host:port
    host_header = request.host or "127.0.0.1:5000"
    if ":" in host_header:
        _, port = host_header.rsplit(":", 1)
    else:
        port = "5000"

    public_host = os.getenv("PUBLIC_HOST")

    if public_host:
        base_url = f"http://{public_host}:{port}/"
    else:
        # Compute local LAN IP (best-effort)
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            lan_ip = s.getsockname()[0]
            s.close()
        except Exception:
            # Fallback to request host without localhost
            lan_ip = request.remote_addr or "127.0.0.1"

        base_url = f"http://{lan_ip}:{port}/"

    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(base_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    return jsonify({"qr_code": f"data:image/png;base64,{img_base64}"})

@app.route('/api/export')
def export_data():
    """Export detection history as CSV"""
    if not detection_history:
        return jsonify({"error": "No data to export"}), 400
    
    df = pd.DataFrame(detection_history)
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)
    
    return send_file(
        io.BytesIO(csv_buffer.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'spam_detection_history_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@app.route('/api/set-threshold', methods=['POST'])
def set_threshold():
    """Set per-user spam probability threshold (0-100)."""
    global thresholds_by_user
    data = request.get_json() or {}
    user_id = str(data.get('user_id', '')).strip()
    value = data.get('threshold')
    if not user_id:
        return jsonify({"status": "error", "message": "user_id required"}), 400
    try:
        value = float(value)
    except Exception:
        return jsonify({"status": "error", "message": "invalid threshold"}), 400
    value = max(0.0, min(100.0, value))
    thresholds_by_user[user_id] = value
    try:
        with open(THRESHOLDS_FILE, 'w', encoding='utf-8') as f:
            json.dump(thresholds_by_user, f, ensure_ascii=False, indent=2)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "ok", "user_id": user_id, "threshold": value})

@app.route('/api/get-threshold', methods=['GET'])
def get_threshold():
    user_id = request.args.get('user_id', '').strip()
    value = thresholds_by_user.get(user_id)
    return jsonify({"user_id": user_id, "threshold": value})

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """Receive user feedback for active learning."""
    global feedback_items
    data = request.get_json() or {}
    item = {
        "message": data.get('message', ''),
        "label": data.get('label'),  # 'Spam' or 'Ham'
        "user_id": data.get('user_id'),
        "timestamp": datetime.now().isoformat()
    }
    if item["label"] not in ("Spam", "Ham"):
        return jsonify({"status": "error", "message": "label must be 'Spam' or 'Ham'"}), 400
    feedback_items.append(item)
    try:
        with open(FEEDBACK_FILE, 'w', encoding='utf-8') as f:
            json.dump(feedback_items, f, ensure_ascii=False, indent=2)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "ok"})

@app.route('/api/metrics', methods=['GET'])
def metrics():
    """Return basic model metadata and current test-time accuracy if available.

    Note: Without a labeled test set on disk, we report cumulative precision/recall
    proxies from feedback (if any). For a true accuracy, add a held-out CSV.
    """
    model_name = type(model).__name__ if model else None
    vectorizer_name = type(vectorizer).__name__ if vectorizer else None

    # Derive quick accuracy from feedback if both classes exist
    tp = tn = fp = fn = None
    accuracy = None
    if feedback_items:
        tp = tn = fp = fn = 0
        for fb in feedback_items:
            pred = predict_spam(fb.get('message', ''))
            is_spam = pred.get('spam_probability', 0) >= 50
            if fb.get('label') == 'Spam':
                if is_spam: tp += 1
                else: fn += 1
            else:
                if is_spam: fp += 1
                else: tn += 1
        total = tp + tn + fp + fn
        if total > 0:
            accuracy = round(((tp + tn) / total) * 100.0, 2)

    # If a local Kaggle test set is present, compute true metrics
    true_metrics = None
    try:
        if os.path.exists(EVAL_FILE) and model and vectorizer:
            df = pd.read_csv(EVAL_FILE)
            text_col = 'message' if 'message' in df.columns else ('text' if 'text' in df.columns else None)
            label_col = 'label' if 'label' in df.columns else None
            if text_col and label_col:
                X = vectorizer.transform(df[text_col].astype(str).tolist())
                y_true_raw = df[label_col].astype(str).str.lower()
                # normalize labels to {0,1}
                y_true = y_true_raw.map(lambda v: 1 if v in ('spam','1','true','yes') else 0).tolist()
                y_pred = model.predict(X).tolist()
                acc = round(accuracy_score(y_true, y_pred) * 100.0, 2)
                prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='binary', zero_division=0)
                true_metrics = {
                    "accuracy": acc,
                    "precision": round(prec * 100.0, 2),
                    "recall": round(rec * 100.0, 2),
                    "f1": round(f1 * 100.0, 2),
                    "samples": int(len(y_true))
                }
    except Exception as e:
        true_metrics = {"error": str(e)}

    return jsonify({
        "model": model_name,
        "vectorizer": vectorizer_name,
        "feedback_count": len(feedback_items),
        "approx_accuracy_from_feedback": accuracy,
        "confusion": {"tp": tp, "tn": tn, "fp": fp, "fn": fn},
        "evaluation": true_metrics
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

