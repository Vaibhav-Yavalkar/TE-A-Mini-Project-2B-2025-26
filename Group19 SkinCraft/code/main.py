#!/usr/bin/env python
"""
Complete skin disease trainer and server
Trains model and starts Flask app
"""
import subprocess
import sys
import os
import time
import json

os.chdir('c:\\Users\\HP\\OneDrive\\Desktop\\SkinDiseaseProject')

print("\n" + "="*80)
print("SKIN DISEASE PROJECT - COMPLETE SETUP")
print("="*80)

# Kill any existing Python processes
print("\n[1] Stopping existing processes...")
try:
    subprocess.run(['taskkill', '/F', '/IM', 'python.exe', '/T'], 
                   capture_output=True, timeout=5)
    time.sleep(2)
except:
    pass

# Run training
print("[2] Starting training (30 epochs with early stopping)...")
print("-"*80)

result = subprocess.run(
    [sys.executable, 'train_fast.py'],
    capture_output=False,
    text=True
)

if result.returncode != 0:
    print(f"ERROR: Training failed with code {result.returncode}")
    sys.exit(1)

# Verify model was created
print("\n[3] Verifying model...")
if not os.path.exists('model.h5'):
    print("ERROR: model.h5 was not created!")
    sys.exit(1)
if not os.path.exists('labels.json'):
    print("ERROR: labels.json was not created!")
    sys.exit(1)

with open('labels.json') as f:
    labels = json.load(f)
    print(f"✅ Model ready with {len(labels)} classes: {list(labels.values())}")

# Start Flask server
print("\n[4] Starting Flask server...")
print("-"*80)
print("\n🚀 Server starting on http://127.0.0.1:5000/")
print("   Upload images to test the predictor\n")

subprocess.run([sys.executable, 'app.py'])
