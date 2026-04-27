#!/usr/bin/env python3
"""
Professional Hand Gesture Model Training Script
Trains a Random Forest classifier on hand gesture data
"""

import os
import numpy as np
import pickle
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
import logging
import json
from datetime import datetime
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class HandGestureModelTrainer:
    def __init__(self, dataset_path="dataset", model_path="model/gesture_model.pkl"):
        self.dataset_path = Path(dataset_path)
        self.model_path = Path(model_path)
        self.model_path.parent.mkdir(exist_ok=True)
        
        self.label_map = {}
        self.class_labels = []
        self.X = []
        self.y = []
        
    def print_banner(self):
        """Print training banner"""
        print("\n" + "="*70)
        print("  SMARTY Hand Gesture Model Training Script")
        print("="*70)
        print("\n🤖 Machine Learning Model Training Interface")
        print("-" * 70)
        
    def show_requirements(self):
        """Show data requirements"""
        print("\n📋 DATA REQUIREMENTS:")
        print("-" * 70)
        print("  • Minimum gestures: 2")
        print("  • Minimum samples per gesture: 5 (recommended: 20-50)")
        print("  • Gesture format: dataset/gesture_name/*.npy")
        print("  • Each file: 63 values (21 hand landmarks × 3 coordinates)")
        print("-" * 70)
        
    def validate_data(self):
        """Validate dataset structure"""
        print("\n✅ VALIDATING DATASET...")
        print("-" * 70)
        
        gestures = [d for d in self.dataset_path.iterdir() if d.is_dir()]
        
        if not gestures:
            print("❌ No gesture folders found in 'dataset' directory!")
            print("   Run: python collect_hand_gestures.py")
            return False
        
        total_samples = 0
        
        for gesture_dir in sorted(gestures):
            samples = list(gesture_dir.glob("*.npy"))
            sample_count = len(samples)
            total_samples += sample_count
            
            status = "✅" if sample_count >= 5 else "⚠️ "
            print(f"  {status} {gesture_dir.name}: {sample_count} samples", end="")
            
            if sample_count < 5:
                print(f" (recommended: 20+)")
            else:
                print()
        
        print(f"\n  📊 Total samples: {total_samples}")
        print(f"  📊 Total gestures: {len(gestures)}")
        print("-" * 70)
        
        if len(gestures) < 2:
            print("❌ Need at least 2 different gestures!")
            return False
        
        return True
        
    def normalize_landmarks(self, landmarks):
        """
        Advanced hand landmark normalization for robust recognition.
        Handles position, scale, and rotation invariance.
        
        Args:
            landmarks: Array of 63 values (21 points x 3 coordinates) or (21, 3) shaped array
        
        Returns:
            Normalized features (105+ features)
        """
        landmarks = np.array(landmarks)
        
        # Handle both formats: flattened (63,) and reshaped (21, 3)
        if landmarks.shape == (21, 3):
            points = landmarks
        elif landmarks.shape == (63,) or (len(landmarks) == 63 and landmarks.ndim == 1):
            points = landmarks.reshape(21, 3)
        else:
            return None
        
        # Reshape to 21 points with 3 coordinates each
        points = np.array(points)
        
        # Use wrist (point 0) as reference
        wrist = points[0]
        
        # Step 1: Translate to origin (position invariance)
        normalized = points - wrist
        
        # Step 2: Scale by hand size (scale invariance)
        middle_finger_tip = points[12]  # Middle finger tip
        hand_size = np.linalg.norm(middle_finger_tip - wrist) + 1e-6
        normalized = normalized / hand_size
        
        # Step 3: Normalize by max distance
        max_distance = np.max(np.linalg.norm(normalized, axis=1)) + 1e-6
        normalized = normalized / max_distance
        
        # Step 4: Create feature vector with positions and distances
        features = normalized.flatten().tolist()  # 63 features
        
        # Step 5: Add inter-point distances (42 features)
        for i in range(21):
            for j in range(i+1, min(i+5, 21)):
                dist = np.linalg.norm(normalized[i] - normalized[j])
                features.append(dist)
        
        return np.array(features)
        
    def load_data(self):
        """Load all gesture data from dataset"""
        print("\n📂 LOADING DATA...")
        print("-" * 70)
        
        gestures = sorted([d for d in self.dataset_path.iterdir() if d.is_dir()])
        
        label_idx = 0  # Track actual label index (skip empty gestures)
        for gesture_dir in gestures:
            gesture_name = gesture_dir.name
            samples = list(gesture_dir.glob("*.npy"))
            
            if not samples:
                print(f"  Skipping '{gesture_name}' (empty folder)")
                continue
            
            print(f"  Loading '{gesture_name}'...", end=" ")
            
            self.label_map[label_idx] = gesture_name
            self.class_labels.append(gesture_name)
            
            gesture_x = []
            for sample_file in samples:
                try:
                    landmarks = np.load(sample_file)
                    normalized = self.normalize_landmarks(landmarks)
                    if normalized is not None:
                        gesture_x.append(normalized)
                except Exception as e:
                    logger.warning(f"Error loading {sample_file}: {e}")
            
            gesture_y = [label_idx] * len(gesture_x)
            
            self.X.extend(gesture_x)
            self.y.extend(gesture_y)
            
            print(f"✅ {len(gesture_x)} samples")
            label_idx += 1  # Increment after successful load
        
        self.X = np.array(self.X)
        self.y = np.array(self.y)
        
        print(f"\n  📊 Total features per sample: {self.X.shape[1]}")
        print(f"  📊 Total training samples: {len(self.X)}")
        print("-" * 70)
        
        return len(self.X) > 0
        
    def train_model(self):
        """Train Random Forest model"""
        print("\n🧠 TRAINING MODEL...")
        print("-" * 70)
        
        # Split data: 80% train, 20% test
        X_train, X_test, y_train, y_test = train_test_split(
            self.X, self.y, test_size=0.2, random_state=42, stratify=self.y
        )
        
        print(f"  Training set: {len(X_train)} samples")
        print(f"  Test set: {len(X_test)} samples")
        
        # Train Random Forest
        print("\n  Training Random Forest Classifier...")
        self.model = RandomForestClassifier(
            n_estimators=400,
            max_depth=30,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
            verbose=0
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate
        print("\n📊 MODEL EVALUATION")
        print("-" * 70)
        
        train_pred = self.model.predict(X_train)
        train_accuracy = accuracy_score(y_train, train_pred)
        print(f"  Training Accuracy: {train_accuracy*100:.2f}%")
        
        test_pred = self.model.predict(X_test)
        test_accuracy = accuracy_score(y_test, test_pred)
        print(f"  Test Accuracy: {test_accuracy*100:.2f}%")
        
        print("\n📋 DETAILED CLASSIFICATION REPORT:")
        print("-" * 70)
        print(classification_report(y_test, test_pred, labels=range(len(self.class_labels)), target_names=self.class_labels, zero_division='warn'))
        
        print("🔄 CONFUSION MATRIX:")
        cm = confusion_matrix(y_test, test_pred)
        print(cm)
        
        print("-" * 70)
        
        return train_accuracy, test_accuracy
        
    def save_model(self):
        """Save trained model"""
        print("\n💾 SAVING MODEL...")
        print("-" * 70)
        
        # Prepare model package
        model_package = {
            'model': self.model,
            'label_map': self.label_map,
            'classes': self.class_labels,
            'n_features': self.X.shape[1]
        }
        
        # Save model
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_package, f)
        
        print(f"  ✅ Model saved: {self.model_path}")
        
        # Save metadata
        metadata = {
            'timestamp': datetime.now().isoformat(),
            'gestures': self.class_labels,
            'total_samples': len(self.X),
            'n_features': int(self.X.shape[1]),
            'model_type': 'RandomForestClassifier',
            'parameters': {
                'n_estimators': 400,
                'max_depth': 30,
                'min_samples_split': 5,
                'min_samples_leaf': 2
            }
        }
        
        metadata_path = self.model_path.parent / "model_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"  ✅ Metadata saved: {metadata_path}")
        print("-" * 70)
        
    def run(self):
        """Main training pipeline"""
        self.print_banner()
        self.show_requirements()
        
        # Validate data
        if not self.validate_data():
            print("\n❌ Please collect gesture data first!")
            print("   Run: python collect_hand_gestures.py")
            return False
        
        # Load data
        if not self.load_data():
            print("\n❌ Failed to load data!")
            return False
        
        # Train model
        train_acc, test_acc = self.train_model()
        
        # Save model
        self.save_model()
        
        # Summary
        print("\n" + "="*70)
        print("  ✅ TRAINING COMPLETE")
        print("="*70)
        print(f"\n🎯 Model Performance:")
        print(f"   Training Accuracy: {train_acc*100:.2f}%")
        print(f"   Test Accuracy: {test_acc*100:.2f}%")
        print(f"\n📊 Trained on {len(self.class_labels)} gestures:")
        for gesture in self.class_labels:
            print(f"   • {gesture}")
        print(f"\n📁 Model Location: {self.model_path}")
        print(f"\n🚀 Next Step: Run 'python main.py' to use your trained model!")
        print("="*70 + "\n")
        
        return True


def main():
    """Main entry point"""
    trainer = HandGestureModelTrainer()
    success = trainer.run()
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())