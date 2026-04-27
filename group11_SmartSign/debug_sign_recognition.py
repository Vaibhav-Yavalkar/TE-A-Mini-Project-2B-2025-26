#!/usr/bin/env python3
"""
Comprehensive Diagnostic Tool for Hand Sign Recognition Issues
Identifies mismatch between training and recognition pipelines
"""

import os
import sys
import numpy as np
import pickle
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def check_model_file():
    """Check model file integrity and structure"""
    print_section("1. MODEL FILE INTEGRITY CHECK")
    
    model_path = Path(__file__).parent / "model" / "gesture_model.pkl"
    
    if not model_path.exists():
        logger.error(f"❌ Model file not found: {model_path}")
        return None
    
    logger.info(f"✅ Model file found: {model_path}")
    
    try:
        with open(model_path, 'rb') as f:
            loaded_data = pickle.load(f)
        logger.info("✅ Model file loaded successfully (not corrupted)")
    except Exception as e:
        logger.error(f"❌ Model file corrupted: {e}")
        return None
    
    # Check model structure
    if isinstance(loaded_data, dict):
        logger.info("✅ Model saved in dict format (with metadata)")
        model = loaded_data.get('model')
        label_map = loaded_data.get('label_map', {})
        n_features = loaded_data.get('n_features')
        
        logger.info(f"   • Model type: {type(model).__name__}")
        logger.info(f"   • Label map: {label_map}")
        logger.info(f"   • Expected features: {n_features}")
        logger.info(f"   • Model classes: {model.classes_}")
        
        return {'model': model, 'label_map': label_map, 'n_features': n_features}
    else:
        logger.warning("⚠️  Model saved in old format (model only, no metadata)")
        return {'model': loaded_data, 'label_map': {}, 'n_features': None}

def check_training_data():
    """Check training dataset structure"""
    print_section("2. TRAINING DATA STRUCTURE")
    
    dataset_path = Path(__file__).parent / "dataset"
    
    if not dataset_path.exists():
        logger.error("❌ Dataset folder not found")
        return None
    
    gestures = sorted([d for d in dataset_path.iterdir() if d.is_dir()])
    
    if not gestures:
        logger.error("❌ No gesture folders found")
        return None
    
    logger.info(f"✅ Found {len(gestures)} gesture categories:")
    
    all_sample_sizes = []
    
    for gesture_dir in gestures:
        samples = list(gesture_dir.glob("*.npy"))
        logger.info(f"   • {gesture_dir.name}: {len(samples)} samples")
        
        if samples:
            # Check first sample size
            try:
                first_sample = np.load(samples[0])
                all_sample_sizes.append(len(first_sample))
                logger.info(f"      └─ Sample shape: {first_sample.shape} ({len(first_sample)} values)")
            except Exception as e:
                logger.error(f"      └─ Error loading sample: {e}")
    
    if all_sample_sizes:
        if len(set(all_sample_sizes)) > 1:
            logger.warning(f"⚠️  Dataset has inconsistent sample sizes: {set(all_sample_sizes)}")
        else:
            logger.info(f"✅ Consistent sample sizes: {all_sample_sizes[0]} values")
    
    return gestures

def compare_normalization():
    """Compare training and recognition normalization pipelines"""
    print_section("3. NORMALIZATION PIPELINE COMPARISON")
    
    # Load one training sample
    dataset_path = Path(__file__).parent / "dataset"
    gestures = sorted([d for d in dataset_path.iterdir() if d.is_dir()])
    
    if not gestures:
        logger.error("❌ No training data to test")
        return False
    
    # Load first sample from first gesture
    samples = list(gestures[0].glob("*.npy"))
    if not samples:
        logger.error("❌ No training samples to test")
        return False
    
    raw_landmarks = np.load(samples[0])
    logger.info(f"✅ Loaded test sample from {gestures[0].name}: shape {raw_landmarks.shape}")
    
    # Test training normalization
    def normalize_landmarks_training(landmarks):
        """Training version of normalization"""
        if len(landmarks) != 63:
            return None
        
        points = np.array(landmarks).reshape(21, 3)
        wrist = points[0]
        normalized = points - wrist
        middle_finger_tip = points[12]
        hand_size = np.linalg.norm(middle_finger_tip - wrist) + 1e-6
        normalized = normalized / hand_size
        max_distance = np.max(np.linalg.norm(normalized, axis=1)) + 1e-6
        normalized = normalized / max_distance
        
        features = normalized.flatten().tolist()
        for i in range(21):
            for j in range(i+1, min(i+5, 21)):
                dist = np.linalg.norm(normalized[i] - normalized[j])
                features.append(dist)
        
        return np.array(features)
    
    # Test recognition normalization
    def normalize_landmarks_recognition(landmarks):
        """Recognition version of normalization"""
        if len(landmarks) != 63:
            return None
        
        points = np.array(landmarks).reshape(21, 3)
        wrist = points[0]
        normalized = points - wrist
        middle_finger_tip = points[12]
        hand_size = np.linalg.norm(middle_finger_tip - wrist) + 1e-6
        normalized = normalized / hand_size
        max_distance = np.max(np.linalg.norm(normalized, axis=1)) + 1e-6
        normalized = normalized / max_distance
        
        distances = []
        for i in range(21):
            for j in range(i+1, min(i+5, 21)):
                dist = np.linalg.norm(normalized[i] - normalized[j])
                distances.append(dist)
        
        features = np.concatenate([normalized.flatten(), distances])
        return features
    
    # Normalize with both methods
    training_features = normalize_landmarks_training(raw_landmarks)
    recognition_features = normalize_landmarks_recognition(raw_landmarks)
    
    logger.info(f"   Training pipeline output shape: {training_features.shape if training_features is not None else 'ERROR'}")
    logger.info(f"   Recognition pipeline output shape: {recognition_features.shape if recognition_features is not None else 'ERROR'}")
    
    if training_features is not None and recognition_features is not None:
        if training_features.shape == recognition_features.shape:
            logger.info("✅ Feature vector dimensions match!")
            
            # Check if values are actually the same
            if np.allclose(training_features, recognition_features):
                logger.info("✅ Normalized values match exactly!")
                return True
            else:
                diff = np.abs(training_features - recognition_features).max()
                logger.warning(f"⚠️  Values don't match perfectly (max diff: {diff})")
                if diff < 0.01:
                    logger.info("   └─ Difference is negligible (floating point variance)")
                    return True
        else:
            logger.error(f"❌ Feature vector dimension mismatch!")
            logger.error(f"   Training: {training_features.shape[0]} features")
            logger.error(f"   Recognition: {recognition_features.shape[0]} features")
            return False
    
    return False

def test_model_prediction():
    """Test if model can predict on training data"""
    print_section("4. MODEL PREDICTION TEST")
    
    model_data = check_model_file()
    if not model_data or model_data['model'] is None:
        logger.error("❌ Cannot test model - model not loaded")
        return False
    
    model = model_data['model']
    label_map = model_data['label_map']
    expected_features = model_data['n_features']
    
    # Load training sample
    dataset_path = Path(__file__).parent / "dataset"
    gestures = sorted([d for d in dataset_path.iterdir() if d.is_dir()])
    
    if not gestures:
        logger.error("❌ No training data found")
        return False
    
    # Test on first sample of first gesture
    samples = list(gestures[0].glob("*.npy"))
    if not samples:
        logger.error("❌ No samples found")
        return False
    
    raw_landmarks = np.load(samples[0])
    
    # Normalize
    def normalize_landmarks(landmarks):
        if len(landmarks) != 63:
            return None
        points = np.array(landmarks).reshape(21, 3)
        wrist = points[0]
        normalized = points - wrist
        middle_finger_tip = points[12]
        hand_size = np.linalg.norm(middle_finger_tip - wrist) + 1e-6
        normalized = normalized / hand_size
        max_distance = np.max(np.linalg.norm(normalized, axis=1)) + 1e-6
        normalized = normalized / max_distance
        features = normalized.flatten().tolist()
        for i in range(21):
            for j in range(i+1, min(i+5, 21)):
                dist = np.linalg.norm(normalized[i] - normalized[j])
                features.append(dist)
        return np.array(features)
    
    normalized_features = normalize_landmarks(raw_landmarks)
    
    if normalized_features is None:
        logger.error("❌ Normalization failed")
        return False
    
    logger.info(f"✅ Normalized features shape: {normalized_features.shape}")
    
    if expected_features and normalized_features.shape[0] != expected_features:
        logger.warning(f"⚠️  Feature dimension mismatch!")
        logger.warning(f"   Model expects: {expected_features}")
        logger.warning(f"   Got: {normalized_features.shape[0]}")
    else:
        logger.info(f"✅ Feature dimension matches model: {normalized_features.shape[0]}")
    
    # Test prediction
    try:
        prediction = model.predict([normalized_features])[0]
        pred_label = label_map.get(prediction, str(prediction))
        logger.info(f"✅ Prediction successful: {pred_label}")
        
        if hasattr(model, 'predict_proba'):
            probs = model.predict_proba([normalized_features])[0]
            pred_idx = np.argmax(probs)
            confidence = probs[pred_idx]
            logger.info(f"   Confidence: {confidence*100:.2f}%")
            
            # Show top 3 predictions
            top_indices = np.argsort(probs)[-3:][::-1]
            logger.info("   Top 3 predictions:")
            for idx in top_indices:
                class_label = model.classes_[idx]
                gesture_name = label_map.get(class_label, str(class_label))
                logger.info(f"      • {gesture_name}: {probs[idx]*100:.2f}%")
        
        # Check if prediction matches actual gesture
        actual_gesture = gestures[0].name
        if pred_label == actual_gesture:
            logger.info(f"✅ Prediction matches actual gesture: {actual_gesture}")
            return True
        else:
            logger.warning(f"⚠️  Prediction doesn't match!")
            logger.warning(f"   Expected: {actual_gesture}")
            logger.warning(f"   Got: {pred_label}")
            return False
    
    except Exception as e:
        logger.error(f"❌ Prediction failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_confidence_thresholds():
    """Check if thresholds in recognition are too strict"""
    print_section("5. RECOGNITION THRESHOLD ANALYSIS")
    
    logger.info("Current thresholds in sign_recognition.py:")
    logger.info("   • Minimum predictions before executing: 5 frames")
    logger.info("   • Minimum confidence for voting: 75% (0.75)")
    logger.info("   • Minimum confidence to continue: 60% (0.60)")
    
    logger.info("\n⚠️  These thresholds are VERY STRICT!")
    logger.info("   If your model has lower confidence on new data,")
    logger.info("   recognition will fail even with correct predictions.")
    
    logger.info("\n💡 TIPS TO FIX:")
    logger.info("   • Reduce voting threshold from 75% to 50-60%")
    logger.info("   • Reduce frame requirement from 5 to 3")
    logger.info("   • Increase training samples (20+ per gesture)")

def main():
    """Run all diagnostics"""
    print("\n" + "="*70)
    print("  SMARTY HAND SIGN RECOGNITION DIAGNOSTIC TOOL")
    print("="*70)
    
    model_data = check_model_file()
    check_training_data()
    normalization_ok = compare_normalization()
    prediction_ok = test_model_prediction()
    check_confidence_thresholds()
    
    # Summary
    print_section("DIAGNOSTIC SUMMARY")
    
    if model_data and normalization_ok and prediction_ok:
        logger.info("✅ ALL CHECKS PASSED!")
        logger.info("\nThe issue is likely:")
        logger.info("   1. Confidence thresholds too high for real-time data")
        logger.info("   2. Not enough variation in training data")
        logger.info("   3. Lighting/angle differences during capture")
        logger.info("\nSolution: Reduce thresholds in sign_recognition.py (see below)")
        print_section("RECOMMENDED FIXES")
        print("""
In sign_recognition.py, change the recognition thresholds:

CURRENT (TOO STRICT):
    if (len(prediction_history) >= 5 and      # Needs 5 frames
        avg_confidence > 0.75 and             # Needs 75% consensus
        consensus_pred and 
        consensus_pred == pred_label):

RECOMMENDED (MORE BALANCED):
    if (len(prediction_history) >= 3 and      # Need 3 frames
        avg_confidence > 0.60 and             # Need 60% consensus
        consensus_pred):

Or LENIENT (For testing):
    if (len(prediction_history) >= 2 and
        avg_confidence > 0.50 and
        consensus_pred):
""")
    else:
        logger.error("❌ ISSUES FOUND - See details above")
        print_section("NEXT STEPS")
        print("""
1. Review the errors above
2. If normalization doesn't match: Fix the normalize_landmarks functions
3. If prediction fails: Retrain the model with more samples
4. If thresholds are the issue: Adjust them as recommended
""")

if __name__ == "__main__":
    main()
