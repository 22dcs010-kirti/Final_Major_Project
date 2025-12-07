#!/usr/bin/env python3
"""
Convert Mobile Model to JSON Format for React Native
====================================================

This script converts the mobile model pickle files to JSON format
that can be used in React Native mobile app.
"""

import joblib
import json
import numpy as np
from pathlib import Path

def convert_model_to_json():
    """Convert mobile model to JSON format."""
    
    print("Converting mobile model to JSON format...")
    print("="*60)
    
    # Load mobile model files
    try:
        model = joblib.load("spam_detector_model_mobile.pkl")
        vectorizer = joblib.load("vectorizer_mobile.pkl")
        selector = joblib.load("feature_selector_mobile.pkl")
        
        print("✓ Model files loaded successfully")
    except Exception as e:
        print(f"✗ Error loading model files: {e}")
        return False
    
    # Extract vocabulary from vectorizer (convert to regular dict with int values)
    vocabulary = {word: int(index) for word, index in vectorizer.vocabulary_.items()}
    print(f"✓ Vocabulary extracted: {len(vocabulary)} words")
    
    # Extract IDF values
    idf = {}
    if hasattr(vectorizer, 'idf_'):
        for word, index in vocabulary.items():
            if index < len(vectorizer.idf_):
                idf[word] = float(vectorizer.idf_[index])
    else:
        # Default IDF if not available
        for word in vocabulary:
            idf[word] = 1.0
    
    print(f"✓ IDF values extracted")
    
    # Get selected feature indices (convert to regular list of ints)
    if hasattr(selector, 'get_support'):
        selected_indices = [int(idx) for idx in selector.get_support(indices=True)]
    else:
        selected_indices = list(range(len(vocabulary)))
    
    print(f"✓ Selected features: {len(selected_indices)}")
    
    # Extract model parameters
    # MultinomialNB stores:
    # - class_log_prior_: log probabilities of classes
    # - feature_log_prob_: log probabilities of features given class
    
    class_log_prior = [float(x) for x in model.class_log_prior_.tolist()]
    print(f"✓ Class log priors extracted: {len(class_log_prior)} classes")
    
    # Extract feature log probabilities
    feature_log_prob = {}
    if hasattr(model, 'feature_log_prob_'):
        feature_log_prob_array = model.feature_log_prob_
        for i in range(min(len(selected_indices), feature_log_prob_array.shape[1])):
            feature_log_prob[i] = {
                0: float(feature_log_prob_array[0, i]),  # Ham
                1: float(feature_log_prob_array[1, i])     # Spam
            }
    print(f"✓ Feature log probabilities extracted: {len(feature_log_prob)} features")
    
    # Create model data structure
    model_data = {
        "vocabulary": vocabulary,
        "idf": idf,
        "featureIndices": selected_indices,
        "classLogPrior": class_log_prior,
        "featureLogProb": feature_log_prob,
        "nFeatures": len(selected_indices),
        "modelType": "MultinomialNB",
        "version": "mobile_lightweight_v1"
    }
    
    # Save to JSON
    output_file = "SpamDetectorApp/assets/models/model_data.json"
    
    # Create directory if it doesn't exist
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(model_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Model converted and saved to: {output_file}")
    
    # Calculate file size
    file_size = Path(output_file).stat().st_size / 1024
    print(f"✓ File size: {file_size:.2f} KB")
    
    # Summary
    print("\n" + "="*60)
    print("CONVERSION SUMMARY")
    print("="*60)
    print(f"Vocabulary size: {len(vocabulary)}")
    print(f"Selected features: {len(selected_indices)}")
    print(f"Model file size: {file_size:.2f} KB")
    print(f"Output file: {output_file}")
    print("\n✓ Model ready for React Native mobile app!")
    
    return True

if __name__ == "__main__":
    success = convert_model_to_json()
    if success:
        print("\n✅ Conversion completed successfully!")
        print("\nNext steps:")
        print("1. Model file is ready in SpamDetectorApp/assets/models/")
        print("2. Build your React Native app")
        print("3. Model will be bundled with the app")
    else:
        print("\n❌ Conversion failed. Please check errors above.")

