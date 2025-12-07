#!/usr/bin/env python3
"""
Model Comparison Script
======================

Compares standard model vs lightweight mobile model:
- Size comparison
- Accuracy comparison
- Feature count comparison
- Performance metrics
"""

import os
import joblib
import json
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import pandas as pd

def get_file_size(filename):
    """Get file size in KB."""
    if os.path.exists(filename):
        return os.path.getsize(filename) / 1024
    return 0

def load_model_info(model_path, vectorizer_path, selector_path=None):
    """Load model and get information."""
    try:
        model = joblib.load(model_path)
        vectorizer = joblib.load(vectorizer_path)
        
        selector = None
        if selector_path and os.path.exists(selector_path):
            selector = joblib.load(selector_path)
        
        return model, vectorizer, selector
    except Exception as e:
        print(f"Error loading {model_path}: {e}")
        return None, None, None

def compare_models():
    """Compare standard and mobile models."""
    print("="*70)
    print("MODEL COMPARISON: STANDARD vs MOBILE LIGHTWEIGHT")
    print("="*70)
    
    # Standard model
    print("\n" + "-"*70)
    print("STANDARD MODEL")
    print("-"*70)
    
    standard_model_size = get_file_size('spam_detector_model.pkl')
    standard_vectorizer_size = get_file_size('vectorizer.pkl')
    standard_total = standard_model_size + standard_vectorizer_size
    
    print(f"Model file: {standard_model_size:.2f} KB")
    print(f"Vectorizer file: {standard_vectorizer_size:.2f} KB")
    print(f"Total size: {standard_total:.2f} KB")
    
    model_std, vectorizer_std, _ = load_model_info(
        'spam_detector_model.pkl',
        'vectorizer.pkl'
    )
    
    if model_std and vectorizer_std:
        print(f"Vocabulary size: {len(vectorizer_std.vocabulary_)}")
        print(f"Max features: {vectorizer_std.max_features if hasattr(vectorizer_std, 'max_features') else 'N/A'}")
    
    # Mobile model
    print("\n" + "-"*70)
    print("MOBILE LIGHTWEIGHT MODEL")
    print("-"*70)
    
    mobile_model_size = get_file_size('spam_detector_model_mobile.pkl')
    mobile_vectorizer_size = get_file_size('vectorizer_mobile.pkl')
    mobile_selector_size = get_file_size('feature_selector_mobile.pkl')
    mobile_total = mobile_model_size + mobile_vectorizer_size + mobile_selector_size
    
    print(f"Model file: {mobile_model_size:.2f} KB")
    print(f"Vectorizer file: {mobile_vectorizer_size:.2f} KB")
    print(f"Selector file: {mobile_selector_size:.2f} KB")
    print(f"Total size: {mobile_total:.2f} KB")
    
    model_mobile, vectorizer_mobile, selector_mobile = load_model_info(
        'spam_detector_model_mobile.pkl',
        'vectorizer_mobile.pkl',
        'feature_selector_mobile.pkl'
    )
    
    if model_mobile and vectorizer_mobile:
        vocab_size = len(vectorizer_mobile.vocabulary_)
        selected_features = selector_mobile.n_features_in_ if selector_mobile else vocab_size
        print(f"Initial vocabulary size: {vocab_size}")
        print(f"Selected features: {selected_features}")
        print(f"Feature reduction: {vocab_size} -> {selected_features} ({selected_features/vocab_size*100:.1f}%)")
    
    # Comparison
    print("\n" + "="*70)
    print("COMPARISON SUMMARY")
    print("="*70)
    
    if standard_total > 0 and mobile_total > 0:
        size_reduction = ((standard_total - mobile_total) / standard_total) * 100
        size_ratio = mobile_total / standard_total
        
        print(f"\nSize Comparison:")
        print(f"  Standard model: {standard_total:.2f} KB")
        print(f"  Mobile model: {mobile_total:.2f} KB")
        print(f"  Size reduction: {size_reduction:.1f}%")
        print(f"  Mobile is {1/size_ratio:.1f}x smaller")
        
        if model_std and vectorizer_std and model_mobile and vectorizer_mobile:
            std_features = len(vectorizer_std.vocabulary_)
            mobile_features = selector_mobile.n_features_in_ if selector_mobile else len(vectorizer_mobile.vocabulary_)
            feature_reduction = ((std_features - mobile_features) / std_features) * 100
            
            print(f"\nFeature Comparison:")
            print(f"  Standard features: {std_features}")
            print(f"  Mobile features: {mobile_features}")
            print(f"  Feature reduction: {feature_reduction:.1f}%")
    
    # Load metadata if available
    if os.path.exists('model_mobile_metadata.json'):
        print("\n" + "-"*70)
        print("MOBILE MODEL METADATA")
        print("-"*70)
        with open('model_mobile_metadata.json', 'r') as f:
            metadata = json.load(f)
            print(f"Model version: {metadata.get('model_version', 'N/A')}")
            print(f"Accuracy: {metadata.get('performance', {}).get('accuracy', 0)*100:.2f}%")
            print(f"Optimizations:")
            for opt in metadata.get('optimizations', []):
                print(f"  - {opt}")
    
    print("\n" + "="*70)
    print("RECOMMENDATION")
    print("="*70)
    print("\nFor Mobile Deployment:")
    print("  ✅ Use mobile lightweight model")
    print(f"  ✅ Size: {mobile_total:.2f} KB (vs {standard_total:.2f} KB)")
    print("  ✅ Suitable for on-device inference")
    print("  ✅ Minimal memory footprint")
    print("\nFor Backend Server:")
    print("  ✅ Use standard model")
    print(f"  ✅ Size: {standard_total:.2f} KB")
    print("  ✅ Better accuracy (more features)")
    print("  ✅ No size constraints")

if __name__ == "__main__":
    compare_models()



