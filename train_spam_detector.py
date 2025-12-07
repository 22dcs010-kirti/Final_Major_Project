#!/usr/bin/env python3
"""
SMS Spam Detection Model Training Script
=======================================

This script trains a Multinomial Naive Bayes classifier with TF-IDF vectorization
to detect spam messages. The trained model matches the specifications found in
your existing model files.

Requirements:
- pandas
- scikit-learn
- numpy
- joblib

Usage:
    python train_spam_detector.py

The script will:
1. Load SMS spam dataset
2. Preprocess the text data
3. Create TF-IDF features
4. Train Multinomial Naive Bayes classifier
5. Evaluate the model
6. Save the trained model and vectorizer
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.metrics import precision_recall_fscore_support
import joblib
import re
import os

def load_sms_dataset():
    """
    Load SMS spam dataset. This function creates a sample dataset
    that matches typical SMS spam detection training data.
    """
    print("Loading SMS dataset...")
    
    # Sample SMS spam dataset (you can replace this with your actual dataset)
    # In practice, you would load from a CSV file like:
    # df = pd.read_csv('sms_spam_dataset.csv')
    
    sample_data = {
        'message': [
            # Spam messages
            "Congratulations! You won a $1000 Walmart gift card. Click to claim now!",
            "FREE MONEY! Click here to claim your prize!",
            "URGENT: Your account will be closed. Verify now!",
            "Win a free iPhone! Text STOP to opt out.",
            "Limited time offer! 50% off everything. Shop now!",
            "You've been selected for a $500 cash prize!",
            "Click here for free money! No strings attached!",
            "URGENT: Your bank account needs verification.",
            "Congratulations! You won $1000! Claim now!",
            "Free gift card worth $200! Click to claim!",
            "Your account is suspended. Verify immediately!",
            "Win big! Text YES to enter our lottery!",
            "Special offer! Get 70% off today only!",
            "You won $500! Click here to claim!",
            "Free money alert! Claim your prize now!",
            "URGENT: Verify your account or lose access!",
            "Congratulations! You're our lucky winner!",
            "Free $100 gift card! Limited time offer!",
            "You've won! Click here to claim your prize!",
            "Special deal! 60% off everything today!",
            
            # Ham (legitimate) messages
            "Hey, are we meeting at the library tomorrow?",
            "Happy Birthday! Have a wonderful day 🎉",
            "Thanks for the meeting today, see you tomorrow.",
            "Can you pick up some milk on your way home?",
            "What time is the movie tonight?",
            "I'll be running 15 minutes late, sorry!",
            "Don't forget about dinner at 7 PM.",
            "How was your day at work?",
            "The weather is beautiful today!",
            "See you at the coffee shop at 3 PM.",
            "Thanks for helping me with the project.",
            "What's for dinner tonight?",
            "I'm going to the gym after work.",
            "Can we reschedule our meeting to tomorrow?",
            "The traffic is terrible today.",
            "I'll call you when I get home.",
            "What's your favorite restaurant?",
            "I'm looking forward to the weekend.",
            "Don't forget to call mom today.",
            "The new movie looks interesting.",
        ],
        'label': [
            # Spam labels (1)
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
            # Ham labels (0)
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
        ]
    }
    
    df = pd.DataFrame(sample_data)
    print(f"Dataset loaded: {len(df)} messages")
    print(f"Spam messages: {sum(df['label'] == 1)}")
    print(f"Ham messages: {sum(df['label'] == 0)}")
    
    return df

def preprocess_text(text):
    """
    Preprocess text data for better feature extraction.
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove special characters and numbers (optional - depends on your needs)
    # text = re.sub(r'[^a-zA-Z\s]', '', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def create_features_and_labels(df):
    """
    Create features and labels from the dataset.
    """
    print("Creating features and labels...")
    
    # Preprocess messages
    df['processed_message'] = df['message'].apply(preprocess_text)
    
    # Separate features and labels
    X = df['processed_message']
    y = df['label']
    
    return X, y

def train_model(X, y):
    """
    Train the spam detection model.
    """
    print("Training the model...")
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training set size: {len(X_train)}")
    print(f"Test set size: {len(X_test)}")
    
    # Create TF-IDF vectorizer (matching your model specifications)
    vectorizer = TfidfVectorizer(
        max_features=3000,        # Use top 3000 features
        stop_words='english',     # Remove English stop words
        lowercase=True,           # Convert to lowercase
        ngram_range=(1, 1),       # Use single words
        min_df=1,                 # Minimum document frequency
        max_df=1.0,               # Maximum document frequency
        smooth_idf=True,          # Smooth IDF weights
        use_idf=True,             # Use IDF weighting
        norm='l2'                 # L2 normalization
    )
    
    # Fit and transform training data
    print("Creating TF-IDF features...")
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    print(f"Feature matrix shape: {X_train_tfidf.shape}")
    print(f"Vocabulary size: {len(vectorizer.vocabulary_)}")
    
    # Train Multinomial Naive Bayes classifier (matching your model specifications)
    model = MultinomialNB(
        alpha=1.0,                # Smoothing parameter
        fit_prior=True,           # Learn class priors from data
        class_prior=None          # Use data to estimate priors
    )
    
    print("Training Multinomial Naive Bayes...")
    model.fit(X_train_tfidf, y_train)
    
    # Make predictions
    y_pred = model.predict(X_test_tfidf)
    
    # Evaluate the model
    print("\n" + "="*50)
    print("MODEL EVALUATION")
    print("="*50)
    
    accuracy = accuracy_score(y_test, y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary')
    
    print(f"Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"Precision: {precision:.4f} ({precision*100:.2f}%)")
    print(f"Recall: {recall:.4f} ({recall*100:.2f}%)")
    print(f"F1-Score: {f1:.4f} ({f1*100:.2f}%)")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Ham', 'Spam']))
    
    print("\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(f"True Negatives (Ham): {cm[0,0]}")
    print(f"False Positives: {cm[0,1]}")
    print(f"False Negatives: {cm[1,0]}")
    print(f"True Positives (Spam): {cm[1,1]}")
    
    return model, vectorizer, X_test, y_test, y_pred

def test_model(model, vectorizer):
    """
    Test the trained model with sample messages.
    """
    print("\n" + "="*50)
    print("MODEL TESTING")
    print("="*50)
    
    test_messages = [
        "Congratulations! You won a $1000 Walmart gift card. Click to claim now!",
        "Hey, are we meeting at the library tomorrow?",
        "Your account is blocked. Reset your password immediately.",
        "Happy Birthday! Have a wonderful day 🎉",
        "FREE MONEY! Click here to claim your prize!",
        "Thanks for the meeting today, see you tomorrow."
    ]
    
    print("Testing predictions on sample messages:")
    print("-" * 40)
    
    for i, message in enumerate(test_messages, 1):
        # Preprocess the message
        processed_message = preprocess_text(message)
        
        # Transform using the trained vectorizer
        X = vectorizer.transform([processed_message])
        
        # Make prediction
        prediction = model.predict(X)[0]
        probabilities = model.predict_proba(X)[0]
        
        result = "SPAM" if prediction == 1 else "HAM"
        spam_prob = probabilities[1] * 100
        ham_prob = probabilities[0] * 100
        
        print(f"{i}. {message}")
        print(f"   Prediction: {result}")
        print(f"   Spam Probability: {spam_prob:.2f}%")
        print(f"   Ham Probability: {ham_prob:.2f}%")
        print()

def save_model(model, vectorizer):
    """
    Save the trained model and vectorizer to files.
    """
    print("\n" + "="*50)
    print("SAVING MODEL")
    print("="*50)
    
    # Save the model
    model_filename = 'spam_detector_model.pkl'
    joblib.dump(model, model_filename)
    print(f"Model saved to: {model_filename}")
    
    # Save the vectorizer
    vectorizer_filename = 'vectorizer.pkl'
    joblib.dump(vectorizer, vectorizer_filename)
    print(f"Vectorizer saved to: {vectorizer_filename}")
    
    # Verify the saved files
    print("\nVerifying saved files...")
    try:
        loaded_model = joblib.load(model_filename)
        loaded_vectorizer = joblib.load(vectorizer_filename)
        print("✓ Model and vectorizer loaded successfully!")
        print(f"✓ Model type: {type(loaded_model).__name__}")
        print(f"✓ Vectorizer type: {type(loaded_vectorizer).__name__}")
        print(f"✓ Vocabulary size: {len(loaded_vectorizer.vocabulary_)}")
    except Exception as e:
        print(f"✗ Error loading saved files: {e}")

def main():
    """
    Main function to run the training pipeline.
    """
    print("SMS Spam Detection Model Training")
    print("=" * 50)
    
    try:
        # Load dataset
        df = load_sms_dataset()
        
        # Create features and labels
        X, y = create_features_and_labels(df)
        
        # Train the model
        model, vectorizer, X_test, y_test, y_pred = train_model(X, y)
        
        # Test the model
        test_model(model, vectorizer)
        
        # Save the model
        save_model(model, vectorizer)
        
        print("\n" + "="*50)
        print("TRAINING COMPLETED SUCCESSFULLY!")
        print("="*50)
        print("Your spam detection model is ready to use!")
        print("Files created:")
        print("- spam_detector_model.pkl")
        print("- vectorizer.pkl")
        
    except Exception as e:
        print(f"Error during training: {e}")
        raise

if __name__ == "__main__":
    main()
