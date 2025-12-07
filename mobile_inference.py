#!/usr/bin/env python3
"""
Mobile Inference Module
=======================

Lightweight inference module for mobile devices.
Can be integrated into mobile app or used standalone.
"""

import joblib
import re
import os

class MobileSpamDetector:
    """Lightweight spam detector for mobile devices."""
    
    def __init__(self, model_dir='.'):
        """Initialize mobile spam detector.
        
        Args:
            model_dir: Directory containing model files
        """
        self.model_dir = model_dir
        self.model = None
        self.vectorizer = None
        self.selector = None
        self.loaded = False
        
    def load_model(self):
        """Load mobile-optimized model files."""
        try:
            model_path = os.path.join(self.model_dir, 'spam_detector_model_mobile.pkl')
            vectorizer_path = os.path.join(self.model_dir, 'vectorizer_mobile.pkl')
            selector_path = os.path.join(self.model_dir, 'feature_selector_mobile.pkl')
            
            if not all(os.path.exists(p) for p in [model_path, vectorizer_path, selector_path]):
                raise FileNotFoundError("Mobile model files not found")
            
            self.model = joblib.load(model_path)
            self.vectorizer = joblib.load(vectorizer_path)
            self.selector = joblib.load(selector_path)
            self.loaded = True
            
            # Calculate model size
            total_size = sum(os.path.getsize(p) for p in [model_path, vectorizer_path, selector_path]) / 1024
            print(f"Mobile model loaded successfully! ({total_size:.2f} KB)")
            return True
            
        except Exception as e:
            print(f"Error loading mobile model: {e}")
            return False
    
    def preprocess(self, text):
        """Preprocess text for mobile inference."""
        # Optimized preprocessing
        text = text.lower()
        # Remove URLs
        text = re.sub(r'http\S+|www\.\S+', '', text)
        # Remove phone numbers
        text = re.sub(r'\d{10,}', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def predict(self, message, threshold=50.0):
        """Predict if message is spam.
        
        Args:
            message: SMS message text
            threshold: Spam probability threshold (0-100)
            
        Returns:
            dict with prediction results
        """
        if not self.loaded:
            if not self.load_model():
                return {"error": "Model not loaded"}
        
        try:
            # Preprocess
            processed = self.preprocess(message)
            
            # Transform
            X = self.vectorizer.transform([processed])
            X_selected = self.selector.transform(X)
            
            # Predict
            prediction = self.model.predict(X_selected)[0]
            probabilities = self.model.predict_proba(X_selected)[0]
            
            spam_prob = probabilities[1] * 100
            ham_prob = probabilities[0] * 100
            
            # Apply threshold
            is_spam = spam_prob >= threshold
            decision = "Spam" if is_spam else "Ham"
            
            return {
                "prediction": decision,
                "confidence": max(spam_prob, ham_prob),
                "spam_probability": spam_prob,
                "ham_probability": ham_prob,
                "threshold": threshold,
                "decision": decision
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def batch_predict(self, messages, threshold=50.0):
        """Predict multiple messages.
        
        Args:
            messages: List of SMS messages
            threshold: Spam probability threshold
            
        Returns:
            List of prediction results
        """
        results = []
        for message in messages:
            result = self.predict(message, threshold)
            result["message"] = message
            results.append(result)
        return results
    
    def get_model_info(self):
        """Get model information."""
        if not self.loaded:
            return {"error": "Model not loaded"}
        
        return {
            "model_type": "MultinomialNB",
            "version": "mobile_lightweight",
            "features": self.selector.n_features_in_,
            "vocabulary_size": len(self.vectorizer.vocabulary_),
            "loaded": True
        }


# Example usage
if __name__ == "__main__":
    print("Mobile Spam Detector - Test")
    print("="*50)
    
    # Initialize detector
    detector = MobileSpamDetector()
    
    # Load model
    if detector.load_model():
        # Test messages
        test_messages = [
            "Congratulations! You won $1000! Click to claim!",
            "Hey, are we meeting tomorrow?",
            "FREE MONEY! Click here now!",
            "Thanks for the meeting today."
        ]
        
        print("\nTesting predictions:")
        print("-"*50)
        
        for msg in test_messages:
            result = detector.predict(msg, threshold=50.0)
            print(f"\nMessage: {msg}")
            print(f"Prediction: {result.get('prediction', 'Error')}")
            print(f"Spam Probability: {result.get('spam_probability', 0):.2f}%")
            print(f"Confidence: {result.get('confidence', 0):.2f}%")
        
        # Model info
        print("\n" + "="*50)
        print("Model Information:")
        print("-"*50)
        info = detector.get_model_info()
        for key, value in info.items():
            print(f"{key}: {value}")
    else:
        print("Failed to load model. Please train mobile model first:")
        print("  python train_lightweight_mobile_model.py")



