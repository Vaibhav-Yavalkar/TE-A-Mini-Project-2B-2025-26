"""
Create a minimal, working preprocessor to fix the prediction error.
This uses only stable sklearn components to avoid version/pickling issues.
"""

import os
import pandas as pd
import numpy as np
import joblib
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, MinMaxScaler, OneHotEncoder, FunctionTransformer
from sklearn.impute import SimpleImputer
import sklearn

# Configure sklearn to output pandas DataFrames
sklearn.set_config(transform_output="pandas")

# Load training data
script_dir = os.path.dirname(os.path.abspath(__file__))
train_path = os.path.join(script_dir, "Dataset", "train.csv")

print(f"Loading training data from {train_path}...")
train = pd.read_csv(train_path)

print(f"Train shape: {train.shape}")
print(f"Train columns: {train.columns.tolist()}")

# Create a minimal preprocessor pipeline
# We'll handle each column type appropriately

# Define column groups
categorical_cols = ['airline', 'source', 'destination', 'additional_info']
datetime_cols = ['date_of_journey', 'dep_time', 'arrival_time']
numeric_cols = ['duration', 'total_stops']

# Categorical preprocessing: impute and one-hot encode
categorical_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='constant', fill_value='Unknown')),
    ('onehot', OneHotEncoder(sparse_output=False, handle_unknown='ignore'))
])

# Date/Time preprocessing: extract basic features and scale
def extract_time_features(X):
    """Extract hour from time strings"""
    X_copy = X.copy()
    for col in X_copy.columns:
        if isinstance(X_copy[col].iloc[0], str) and ':' in str(X_copy[col].iloc[0]):
            # Extract hour from HH:MM format
            X_copy[col] = X_copy[col].astype(str).str.split(':').str[0].astype(float)
        elif isinstance(X_copy[col].iloc[0], str) and '-' in str(X_copy[col].iloc[0]):
            # Extract month from DD-MM-YYYY format
            X_copy[col] = X_copy[col].astype(str).str.split('-').str[1].astype(float)
    return X_copy

datetime_transformer = Pipeline(steps=[
    ('extractor', FunctionTransformer(extract_time_features, validate=False)),
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', MinMaxScaler())
])

# Numeric preprocessing: impute and scale
numeric_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler())
])

# Combine all transformers
preprocessor = ColumnTransformer(
    transformers=[
        ('cat', categorical_transformer, categorical_cols),
        ('datetime', datetime_transformer, datetime_cols),
        ('num', numeric_transformer, numeric_cols)
    ],
    remainder='drop'
)

# Fit the preprocessor
print("\nFitting preprocessor on training data...")
try:
    X_train = train.drop(columns='price')
    y_train = train['price']
    preprocessor.fit(X_train, y_train)
    print("SUCCESS: Preprocessor fitted")
except Exception as e:
    print(f"ERROR fitting preprocessor: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Test transform
print("\nTesting preprocessor transform...")
try:
    transformed = preprocessor.transform(X_train)
    print(f"SUCCESS: Transform successful, output shape: {transformed.shape}")
except Exception as e:
    print(f"ERROR transforming: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Save the preprocessor
preprocessor_path = os.path.join(script_dir, "preprocessor.joblib")
print(f"\nSaving preprocessor to {preprocessor_path}...")

try:
    joblib.dump(preprocessor, preprocessor_path, compress=3)
    print(f"SUCCESS: Preprocessor saved")
    
    # Verify file
    file_size = os.path.getsize(preprocessor_path)
    print(f"  File size: {file_size:,} bytes")
    
    # Load and verify
    loaded = joblib.load(preprocessor_path)
    test_transform = loaded.transform(X_train.head(1))
    print(f"SUCCESS: Preprocessor verified, loaded and transformed sample data")
    
except Exception as e:
    print(f"ERROR saving preprocessor: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\n" + "="*70)
print("SUCCESS: preprocessor.joblib has been created and verified!")
print("="*70)
