"""
Final build of preprocessor that imports extract_time_features from api_server.
This ensures the pickled function references are correct.
"""

import os
import sys
import pandas as pd
import numpy as np
import joblib

# Add the script directory to the path so we can import api_server
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

# Import extract_time_features from api_server
from api_server import extract_time_features

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, MinMaxScaler, OneHotEncoder, FunctionTransformer
from sklearn.impute import SimpleImputer
import sklearn

# Configure sklearn to output pandas DataFrames
sklearn.set_config(transform_output="pandas")

# Load training data
train_path = os.path.join(script_dir, "Dataset", "train.csv")

print(f"Loading training data...")
train = pd.read_csv(train_path)
print(f"Train shape: {train.shape}")

# Define column groups
categorical_cols = ['airline', 'source', 'destination', 'additional_info']
datetime_cols = ['date_of_journey', 'dep_time', 'arrival_time']
numeric_cols = ['duration', 'total_stops']

# Categorical preprocessing
categorical_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='constant', fill_value='Unknown')),
    ('onehot', OneHotEncoder(sparse_output=False, handle_unknown='ignore'))
])

# DateTime preprocessing - using extract_time_features from api_server
datetime_transformer = Pipeline(steps=[
    ('extractor', FunctionTransformer(extract_time_features, validate=False)),
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', MinMaxScaler())
])

# Numeric preprocessing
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

print("\nFitting preprocessor...")
try:
    X_train = train.drop(columns='price')
    y_train = train['price']
    preprocessor.fit(X_train, y_train)
    print("SUCCESS: Fitted")
except Exception as e:
    print(f"ERROR: {e}")
    exit(1)

print("\nTesting preprocessor transform...")
try:
    transformed = preprocessor.transform(X_train)
    print(f"SUCCESS: Output shape: {transformed.shape}")
except Exception as e:
    print(f"ERROR: {e}")
    exit(1)

# Save the preprocessor
preprocessor_path = os.path.join(script_dir, "preprocessor.joblib")
print(f"\nSaving preprocessor to preprocessor.joblib...")

try:
    joblib.dump(preprocessor, preprocessor_path, compress=3)
    print("SUCCESS: Saved")
    
    # Verify
    file_size = os.path.getsize(preprocessor_path)
    print(f"  File size: {file_size:,} bytes")
    
    loaded = joblib.load(preprocessor_path)
    test_transform = loaded.transform(X_train.head(1))
    print(f"SUCCESS: Verified - loaded and transformed sample")
    
except Exception as e:
    print(f"ERROR saving: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\n" + "="*70)
print("SUCCESS: preprocessor.joblib is ready!")
print("="*70)
