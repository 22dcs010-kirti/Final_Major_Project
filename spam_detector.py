import joblib
model = joblib.load("spam_detector_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

messages = [
    "Congratulations! You won a $1000 Walmart gift card. Click to claim now!",
    "Hey, are we meeting at the library tomorrow?",
    "Your account is blocked. Reset your password immediately.",
    "Happy Birthday! Have a wonderful day 🎉"
]
X_new = vectorizer.transform(messages)
predictions = model.predict(X_new)
for msg, pred in zip(messages, predictions):
    print(f"{msg} --> {'Spam' if pred == 1 else 'Ham'}")
