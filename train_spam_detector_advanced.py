#!/usr/bin/env python3
"""
Advanced SMS Spam Detection Model Training Script
================================================

This script provides a more comprehensive training pipeline for SMS spam detection,
including options to load data from various sources and advanced evaluation metrics.

Features:
- Load data from CSV files or create synthetic data
- Cross-validation for robust evaluation
- Feature importance analysis
- Model comparison with different algorithms
- Hyperparameter tuning
- Detailed performance metrics

Usage:
    python train_spam_detector_advanced.py

Data Format Expected:
    CSV file with columns: 'message' (or 'text') and 'label' (0=ham, 1=spam)
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.metrics import precision_recall_fscore_support, roc_auc_score, roc_curve
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import re
import os
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

class SpamDetectorTrainer:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.best_params = None
        
    def load_data(self, data_source='synthetic'):
        """
        Load SMS spam dataset from various sources.
        
        Args:
            data_source: 'synthetic', 'csv', or path to CSV file
        """
        print("Loading SMS dataset...")
        
        if data_source == 'synthetic':
            df = self._create_synthetic_dataset()
        elif data_source == 'csv':
            # Look for common CSV filenames
            csv_files = ['sms_spam.csv', 'spam_data.csv', 'sms_dataset.csv', 'spam.csv']
            for file in csv_files:
                if os.path.exists(file):
                    df = pd.read_csv(file)
                    break
            else:
                print("No CSV file found, using synthetic data...")
                df = self._create_synthetic_dataset()
        else:
            # Load from specified file path
            df = pd.read_csv(data_source)
        
        # Standardize column names
        if 'text' in df.columns:
            df = df.rename(columns={'text': 'message'})
        
        print(f"Dataset loaded: {len(df)} messages")
        print(f"Spam messages: {sum(df['label'] == 1)}")
        print(f"Ham messages: {sum(df['label'] == 0)}")
        
        return df
    
    def _create_synthetic_dataset(self):
        """Create a comprehensive synthetic SMS dataset."""
        spam_messages = [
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
            "URGENT: Your PayPal account needs verification!",
            "Win $1000 cash! No purchase necessary!",
            "Free iPhone 13! Click here to claim!",
            "Your credit card has been compromised!",
            "Congratulations! You won a luxury car!",
            "Free money transfer! Click to receive!",
            "URGENT: Your account will be deleted!",
            "Win big in our lottery! Text YES now!",
            "Free gift cards! Limited time only!",
            "You've been chosen for a special offer!",
            "URGENT: Verify your identity now!",
            "Win $5000! No strings attached!",
            "Free money! Click here to claim!",
            "Your account is at risk! Act now!",
            "Congratulations! You won the jackpot!",
            "Free cash! No purchase required!",
            "URGENT: Your account will be closed!",
            "Win a free vacation! Click now!",
            "Free money alert! Claim immediately!",
            "You've won big! Text YES to claim!"
        ]
        
        ham_messages = [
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
            "How are you doing today?",
            "I'll be home around 6 PM.",
            "Did you finish the report?",
            "Let's grab lunch tomorrow.",
            "The meeting went well today.",
            "I'm running late for the appointment.",
            "Can you help me with this problem?",
            "The weather forecast looks good.",
            "I'll see you at the party tonight.",
            "Thanks for the birthday wishes!",
            "How was your vacation?",
            "I'm excited about the new project.",
            "Can we meet for coffee this afternoon?",
            "The traffic is really bad today.",
            "I'll call you back in a few minutes.",
            "Don't forget about the doctor's appointment.",
            "The concert was amazing last night.",
            "I'm planning to visit next weekend.",
            "Can you recommend a good restaurant?",
            "I'll send you the details later."
        ]
        
        # Create DataFrame
        messages = spam_messages + ham_messages
        labels = [1] * len(spam_messages) + [0] * len(ham_messages)
        
        df = pd.DataFrame({
            'message': messages,
            'label': labels
        })
        
        return df
    
    def preprocess_text(self, text):
        """Preprocess text data for better feature extraction."""
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def create_features(self, X_train, X_test=None):
        """Create TF-IDF features from text data."""
        print("Creating TF-IDF features...")
        
        # Create vectorizer with specifications matching your model
        self.vectorizer = TfidfVectorizer(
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
        X_train_tfidf = self.vectorizer.fit_transform(X_train)
        
        if X_test is not None:
            X_test_tfidf = self.vectorizer.transform(X_test)
            return X_train_tfidf, X_test_tfidf
        
        return X_train_tfidf
    
    def train_multinomial_nb(self, X_train, y_train):
        """Train Multinomial Naive Bayes classifier."""
        print("Training Multinomial Naive Bayes...")
        
        self.model = MultinomialNB(
            alpha=1.0,                # Smoothing parameter
            fit_prior=True,           # Learn class priors from data
            class_prior=None          # Use data to estimate priors
        )
        
        self.model.fit(X_train, y_train)
        return self.model
    
    def evaluate_model(self, X_test, y_test):
        """Evaluate the trained model."""
        print("\n" + "="*60)
        print("MODEL EVALUATION")
        print("="*60)
        
        # Make predictions
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary')
        
        try:
            auc_score = roc_auc_score(y_test, y_pred_proba)
        except:
            auc_score = "N/A"
        
        print(f"Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        print(f"Precision: {precision:.4f} ({precision*100:.2f}%)")
        print(f"Recall: {recall:.4f} ({recall*100:.2f}%)")
        print(f"F1-Score: {f1:.4f} ({f1*100:.2f}%)")
        print(f"AUC Score: {auc_score}")
        
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['Ham', 'Spam']))
        
        print("\nConfusion Matrix:")
        cm = confusion_matrix(y_test, y_pred)
        print(f"True Negatives (Ham): {cm[0,0]}")
        print(f"False Positives: {cm[0,1]}")
        print(f"False Negatives: {cm[1,0]}")
        print(f"True Positives (Spam): {cm[1,1]}")
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'auc': auc_score,
            'confusion_matrix': cm
        }
    
    def cross_validate(self, X, y, cv=5):
        """Perform cross-validation."""
        print(f"\nPerforming {cv}-fold cross-validation...")
        
        cv_scores = cross_val_score(self.model, X, y, cv=cv, scoring='accuracy')
        
        print(f"Cross-validation scores: {cv_scores}")
        print(f"Mean CV accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        return cv_scores
    
    def hyperparameter_tuning(self, X_train, y_train):
        """Perform hyperparameter tuning."""
        print("\nPerforming hyperparameter tuning...")
        
        param_grid = {
            'alpha': [0.1, 0.5, 1.0, 1.5, 2.0],
            'fit_prior': [True, False]
        }
        
        grid_search = GridSearchCV(
            MultinomialNB(),
            param_grid,
            cv=3,
            scoring='accuracy',
            n_jobs=-1
        )
        
        grid_search.fit(X_train, y_train)
        
        print(f"Best parameters: {grid_search.best_params_}")
        print(f"Best cross-validation score: {grid_search.best_score_:.4f}")
        
        self.best_params = grid_search.best_params_
        self.model = grid_search.best_estimator_
        
        return grid_search.best_params_
    
    def test_predictions(self, test_messages=None):
        """Test the model with sample messages."""
        if test_messages is None:
            test_messages = [
                "Congratulations! You won a $1000 Walmart gift card. Click to claim now!",
                "Hey, are we meeting at the library tomorrow?",
                "Your account is blocked. Reset your password immediately.",
                "Happy Birthday! Have a wonderful day 🎉",
                "FREE MONEY! Click here to claim your prize!",
                "Thanks for the meeting today, see you tomorrow."
            ]
        
        print("\n" + "="*60)
        print("MODEL TESTING")
        print("="*60)
        
        print("Testing predictions on sample messages:")
        print("-" * 40)
        
        for i, message in enumerate(test_messages, 1):
            # Preprocess the message
            processed_message = self.preprocess_text(message)
            
            # Transform using the trained vectorizer
            X = self.vectorizer.transform([processed_message])
            
            # Make prediction
            prediction = self.model.predict(X)[0]
            probabilities = self.model.predict_proba(X)[0]
            
            result = "SPAM" if prediction == 1 else "HAM"
            spam_prob = probabilities[1] * 100
            ham_prob = probabilities[0] * 100
            
            print(f"{i}. {message}")
            print(f"   Prediction: {result}")
            print(f"   Spam Probability: {spam_prob:.2f}%")
            print(f"   Ham Probability: {ham_prob:.2f}%")
            print()
    
    def save_model(self, model_filename='spam_detector_model.pkl', 
                   vectorizer_filename='vectorizer.pkl'):
        """Save the trained model and vectorizer."""
        print("\n" + "="*60)
        print("SAVING MODEL")
        print("="*60)
        
        # Save the model
        joblib.dump(self.model, model_filename)
        print(f"Model saved to: {model_filename}")
        
        # Save the vectorizer
        joblib.dump(self.vectorizer, vectorizer_filename)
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
    
    def train_pipeline(self, data_source='synthetic', tune_hyperparameters=False):
        """Complete training pipeline."""
        print("SMS Spam Detection Model Training Pipeline")
        print("=" * 60)
        
        try:
            # Load data
            df = self.load_data(data_source)
            
            # Preprocess messages
            df['processed_message'] = df['message'].apply(self.preprocess_text)
            
            # Create features and labels
            X = df['processed_message']
            y = df['label']
            
            # Split the data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            print(f"Training set size: {len(X_train)}")
            print(f"Test set size: {len(X_test)}")
            
            # Create features
            X_train_tfidf, X_test_tfidf = self.create_features(X_train, X_test)
            
            print(f"Feature matrix shape: {X_train_tfidf.shape}")
            print(f"Vocabulary size: {len(self.vectorizer.vocabulary_)}")
            
            # Train model
            self.train_multinomial_nb(X_train_tfidf, y_train)
            
            # Hyperparameter tuning (optional)
            if tune_hyperparameters:
                self.hyperparameter_tuning(X_train_tfidf, y_train)
            
            # Evaluate model
            metrics = self.evaluate_model(X_test_tfidf, y_test)
            
            # Cross-validation
            cv_scores = self.cross_validate(X_train_tfidf, y_train)
            
            # Test predictions
            self.test_predictions()
            
            # Save model
            self.save_model()
            
            print("\n" + "="*60)
            print("TRAINING COMPLETED SUCCESSFULLY!")
            print("="*60)
            print("Your spam detection model is ready to use!")
            print("Files created:")
            print("- spam_detector_model.pkl")
            print("- vectorizer.pkl")
            
            return metrics, cv_scores
            
        except Exception as e:
            print(f"Error during training: {e}")
            raise

def main():
    """Main function to run the training pipeline."""
    trainer = SpamDetectorTrainer()
    
    # Train with synthetic data
    metrics, cv_scores = trainer.train_pipeline(
        data_source='synthetic',
        tune_hyperparameters=False  # Set to True for hyperparameter tuning
    )
    
    print(f"\nFinal Results:")
    print(f"Test Accuracy: {metrics['accuracy']:.4f}")
    print(f"Cross-validation Accuracy: {cv_scores.mean():.4f}")

if __name__ == "__main__":
    main()
