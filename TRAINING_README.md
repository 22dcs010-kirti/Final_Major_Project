# SMS Spam Detection Model Training Scripts

This directory contains comprehensive training scripts for the SMS spam detection model used in your Flask application.

## Files Overview

### Training Scripts
- **`train_spam_detector.py`** - Basic training script with synthetic data
- **`train_spam_detector_advanced.py`** - Advanced training script with more features

### Model Files (Generated)
- **`spam_detector_model.pkl`** - Trained Multinomial Naive Bayes classifier
- **`vectorizer.pkl`** - TF-IDF vectorizer for text preprocessing

### Information Files
- **`model_info.txt`** - Detailed model specifications
- **`vectorizer_info.txt`** - Detailed vectorizer specifications

## Quick Start

### Basic Training (Recommended for beginners)
```bash
python train_spam_detector.py
```

### Advanced Training (With hyperparameter tuning)
```bash
python train_spam_detector_advanced.py
```

## Model Specifications

### Algorithm: Multinomial Naive Bayes
- **Type**: `MultinomialNB` from scikit-learn
- **Alpha**: 1.0 (smoothing parameter)
- **Fit Prior**: True (learns class priors from data)
- **Classes**: [0, 1] where 0=Ham, 1=Spam

### Text Vectorization: TF-IDF
- **Type**: `TfidfVectorizer` from scikit-learn
- **Max Features**: 3000 (uses top 3000 most important words)
- **Stop Words**: English stop words removed
- **N-grams**: Single words (1,1)
- **Normalization**: L2 normalization
- **IDF Smoothing**: Enabled

## Training Process

### 1. Data Loading
The scripts can load data from:
- **Synthetic data** (default) - Pre-defined spam/ham messages
- **CSV files** - Your own dataset
- **Custom file paths** - Specify your data source

### 2. Text Preprocessing
- Convert to lowercase
- Remove extra whitespace
- Optional: Remove special characters (configurable)

### 3. Feature Creation
- TF-IDF vectorization
- Vocabulary size: 3000 words
- English stop words removal

### 4. Model Training
- Train-test split (80-20)
- Multinomial Naive Bayes training
- Optional hyperparameter tuning

### 5. Evaluation
- Accuracy, Precision, Recall, F1-Score
- Confusion matrix
- Classification report
- Cross-validation (advanced script)

### 6. Model Saving
- Save trained model as `.pkl` file
- Save vectorizer as `.pkl` file
- Verify saved files

## Using Your Own Data

### CSV Format Expected
```csv
message,label
"Congratulations! You won $1000!",1
"Hey, how are you?",0
```

### Column Names
- **message** (or **text**): The SMS message content
- **label**: 0 for Ham (legitimate), 1 for Spam

### Load Your Data
```python
# In train_spam_detector_advanced.py
trainer = SpamDetectorTrainer()
metrics, cv_scores = trainer.train_pipeline(
    data_source='your_data.csv',  # Path to your CSV file
    tune_hyperparameters=True
)
```

## Model Performance

### Typical Results
- **Accuracy**: 95-99% (depending on data quality)
- **Precision**: High (low false positives)
- **Recall**: High (catches most spam)
- **F1-Score**: Balanced precision and recall

### Test Examples
The model correctly identifies:
- ✅ "Congratulations! You won $1000!" → SPAM (93.88%)
- ✅ "Hey, are we meeting tomorrow?" → HAM (99.52%)
- ✅ "FREE MONEY! Click here!" → SPAM (89.51%)

## Integration with Flask App

The trained model files are automatically compatible with your Flask application:

```python
# In app.py
model = joblib.load("spam_detector_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

# Use for predictions
X = vectorizer.transform([message])
prediction = model.predict(X)[0]
probabilities = model.predict_proba(X)[0]
```

## Advanced Features

### Hyperparameter Tuning
The advanced script includes:
- Grid search for optimal parameters
- Cross-validation for robust evaluation
- Multiple algorithm comparison
- Feature importance analysis

### Model Comparison
You can compare different algorithms:
- Multinomial Naive Bayes
- Support Vector Machine (SVM)
- Random Forest
- Logistic Regression

## Troubleshooting

### Common Issues
1. **Version Warnings**: Ignore sklearn version warnings - models are compatible
2. **Memory Issues**: Reduce `max_features` if you have limited memory
3. **Low Accuracy**: Ensure balanced dataset with quality examples

### Dependencies
```bash
pip install pandas scikit-learn numpy joblib matplotlib seaborn
```

## Customization

### Modify Vectorizer Parameters
```python
vectorizer = TfidfVectorizer(
    max_features=5000,      # Increase vocabulary
    ngram_range=(1, 2),    # Use bigrams
    min_df=2,              # Minimum document frequency
    max_df=0.95            # Maximum document frequency
)
```

### Add Custom Preprocessing
```python
def custom_preprocess(text):
    # Your custom preprocessing logic
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)  # Remove special chars
    return text
```

## Next Steps

1. **Train with your data**: Replace synthetic data with real SMS dataset
2. **Tune hyperparameters**: Use the advanced script for optimization
3. **Deploy**: Use the trained model in your Flask application
4. **Monitor**: Track model performance in production
5. **Retrain**: Periodically retrain with new data

## Support

For questions or issues:
1. Check the model specifications in `model_info.txt`
2. Review the training logs for error messages
3. Ensure your data format matches the expected structure
4. Verify all dependencies are installed

---

**Note**: The model files generated by these scripts are compatible with your existing Flask application and will work seamlessly with the current implementation.
