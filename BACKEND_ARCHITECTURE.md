# Backend Architecture Documentation

## Overview
This document explains the backend architecture of the SMS Spam Detection system, addressing the panel's request to focus on backend implementation.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Mobile App (React Native)                 │
│  - SpamDetector.tsx                                          │
│  - BatchProcessor.tsx                                        │
│  - Analytics.tsx                                             │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST API
                       │ (JSON requests/responses)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Flask Backend Server (app.py)                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  API Layer (REST Endpoints)                          │  │
│  │  - /api/predict          (Single message)            │  │
│  │  - /api/batch-predict   (Multiple messages)         │  │
│  │  - /api/analytics       (Statistics)                │  │
│  │  - /api/feedback        (User corrections)          │  │
│  │  - /api/set-threshold   (User preferences)          │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  ML Inference Layer                                  │  │
│  │  - predict_spam()                                    │  │
│  │  - analyze_message_features()                       │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Model Loading (Startup)                             │  │
│  │  - spam_detector_model.pkl (3.6 KB)                 │  │
│  │  - vectorizer.pkl (4.6 KB)                           │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Data Persistence Layer                              │  │
│  │  - detection_history.json (Detection logs)           │  │
│  │  - thresholds.json (User preferences)                │  │
│  │  - feedback.json (Training data)                      │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Flask Application Server (`app.py`)

**Purpose**: RESTful API server that handles all ML inference requests

**Key Features**:
- **Model Loading**: Loads pre-trained ML model and vectorizer at startup
- **Request Handling**: Processes HTTP POST/GET requests from mobile app
- **Response Formatting**: Returns JSON responses with predictions and analysis
- **Data Persistence**: Saves detection history, thresholds, and feedback to JSON files

**Technology Stack**:
- Flask (Python web framework)
- scikit-learn (ML model)
- joblib (model serialization)
- pandas (data analysis)

### 2. ML Inference Engine

**Function: `predict_spam(message)`**
```python
Input: SMS message (string)
Process:
  1. Preprocess text (lowercase, normalize)
  2. Transform to TF-IDF features using vectorizer
  3. Run Multinomial Naive Bayes prediction
  4. Calculate probabilities (spam/ham)
  5. Store in detection history
Output: {
  "prediction": "Spam" or "Ham",
  "confidence": 95.2,
  "spam_probability": 95.2,
  "ham_probability": 4.8
}
```

**Function: `analyze_message_features(message)`**
```python
Extracts features:
- Length, word count
- Uppercase ratio, digit count
- Special characters
- URL detection
- Phone number detection
- Spam keywords found
```

### 3. API Endpoints

#### `/api/predict` (POST)
**Purpose**: Classify single SMS message

**Request**:
```json
{
  "message": "Congratulations! You won $1000!",
  "user_id": "userA",
  "threshold": 98.0
}
```

**Response**:
```json
{
  "prediction": {
    "prediction": "Spam",
    "confidence": 95.2,
    "spam_probability": 95.2,
    "ham_probability": 4.8
  },
  "analysis": {
    "length": 28,
    "word_count": 5,
    "spam_keywords_found": ["congratulations", "won"]
  },
  "threshold": 98.0,
  "decision": "allow",
  "needs_review": false
}
```

#### `/api/batch-predict` (POST)
**Purpose**: Classify multiple messages efficiently

**Request**:
```json
{
  "messages": ["Message 1", "Message 2", "Message 3"]
}
```

**Response**:
```json
{
  "results": [
    {
      "message": "Message 1",
      "prediction": {...},
      "analysis": {...}
    },
    ...
  ]
}
```

#### `/api/analytics` (GET)
**Purpose**: Get detection statistics

**Response**:
```json
{
  "total_detections": 150,
  "spam_count": 45,
  "ham_count": 105,
  "spam_percentage": 30.0,
  "avg_confidence": 87.5,
  "hourly_distribution": [...],
  "daily_distribution": [...]
}
```

#### `/api/feedback` (POST)
**Purpose**: Collect user corrections for model improvement

**Request**:
```json
{
  "user_id": "userA",
  "message": "Congratulations! You won!",
  "label": "Spam"
}
```

#### `/api/set-threshold` (POST)
**Purpose**: Set per-user spam detection threshold

**Request**:
```json
{
  "user_id": "userA",
  "threshold": 98.0
}
```

### 4. Data Persistence

**File: `detection_history.json`**
- Stores all detection results with timestamps
- Used for analytics and model evaluation
- Limited to last 1000 detections (configurable)

**File: `thresholds.json`**
- Stores per-user spam probability thresholds
- Format: `{"userA": 98.0, "userB": 50.0}`
- Allows personalized spam detection sensitivity

**File: `feedback.json`**
- Stores user corrections for model retraining
- Format: Array of `{message, label, user_id, timestamp}`
- Used to improve model accuracy over time

## Model Details

### Model Type
- **Algorithm**: Multinomial Naive Bayes
- **Feature Extraction**: TF-IDF Vectorization
- **Vocabulary Size**: 3000 features (standard) / 1000 features (mobile)
- **Model Size**: ~8 KB total (3.6 KB model + 4.6 KB vectorizer)

### Model Loading Process
```python
# At server startup
model = joblib.load("spam_detector_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

# Model stays in memory for fast inference
# No reloading needed for each request
```

### Inference Process
```python
# For each request:
1. Preprocess message (lowercase, normalize)
2. Transform: vectorizer.transform([message])
3. Predict: model.predict(X) and model.predict_proba(X)
4. Apply threshold: Compare spam_probability with user threshold
5. Return result with confidence scores
```

## Performance Characteristics

### Latency
- **Single prediction**: ~5-10ms (model inference only)
- **With API overhead**: ~50-100ms (including network)
- **Batch processing**: ~10-20ms per message (optimized)

### Memory Usage
- **Model in memory**: ~2-3 MB (loaded model objects)
- **Per-request memory**: <1 KB (temporary objects)
- **Total server memory**: ~50-100 MB (Flask + model + overhead)

### Scalability
- **Concurrent requests**: Handles 10-50 requests/second (single-threaded)
- **Production scaling**: Use Gunicorn with multiple workers
- **Database option**: Can migrate JSON files to SQLite/PostgreSQL for larger scale

## Security Considerations

1. **Input Validation**: All messages are validated before processing
2. **Error Handling**: Graceful error handling prevents crashes
3. **Rate Limiting**: Can be added to prevent abuse
4. **Authentication**: Can be added for production deployment

## Deployment Options

### Development (Current)
```bash
python app.py
# Runs on http://127.0.0.1:5000
```

### Production (Recommended)
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
# 4 worker processes for better concurrency
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## Backend Advantages

1. **Centralized Processing**: Single model instance serves all users
2. **Easy Updates**: Update model without app updates
3. **Analytics**: Centralized logging and statistics
4. **Resource Efficiency**: Model loaded once, shared across requests
5. **Privacy Control**: Data stays on your server, not third-party cloud

## Future Enhancements

1. **Database Integration**: Replace JSON files with SQLite/PostgreSQL
2. **Caching**: Add Redis for frequently accessed data
3. **Model Versioning**: Support multiple model versions
4. **A/B Testing**: Test different models simultaneously
5. **Real-time Retraining**: Automatically retrain with feedback

## Conclusion

The backend architecture provides:
- **Efficient ML inference** with minimal latency
- **Scalable design** that can handle multiple users
- **Privacy-focused** approach (data stays on your server)
- **Extensible structure** for future enhancements

This architecture demonstrates a production-ready backend that efficiently serves ML predictions while maintaining privacy and performance.



