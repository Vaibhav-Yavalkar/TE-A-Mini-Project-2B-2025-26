# 🤖 SMARTY Model Training Guide

Complete guide to collect your own hand gesture data and train a custom machine learning model.

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [System Requirements](#system-requirements)
3. [Data Collection](#data-collection)
4. [Model Training](#model-training)
5. [Evaluation & Testing](#evaluation--testing)
6. [Advanced Options](#advanced-options)
7. [Troubleshooting](#troubleshooting)

---

## 🚀 Quick Start

**Complete workflow in 3 steps:**

```bash
# Step 1: Collect gesture data (collect ~30 samples per gesture)
python collect_hand_gestures.py

# Step 2: Train the model
python train_model.py

# Step 3: Use your trained model
python main.py
```

---

## ⚙️ System Requirements

### Hardware
- **Webcam**: Any USB or built-in camera (1280×720 minimum recommended)
- **RAM**: 4GB minimum (8GB recommended for training)
- **Processor**: Any modern CPU
- **Storage**: 500MB for dataset + model

### Software
```
Python 3.7+
opencv-python
mediapipe
scikit-learn
numpy
```

### Install all dependencies
```bash
pip install -r requirements.txt
```

---

## 📸 Data Collection

### Step 1: Understand What Gets Collected

Each gesture is stored as:
```
dataset/
├── hello/
│   ├── 0.npy
│   ├── 1.npy
│   ├── ...
│   └── metadata.json
├── stop/
│   ├── 0.npy
│   ├── 1.npy
│   └── ...
└── thank_you/
    └── ...
```

Each `.npy` file contains **63 values** (21 hand landmarks × 3 coordinates: x, y, z)

### Step 2: Run Data Collector

```bash
python collect_hand_gestures.py
```

### Step 3: Interface Guide

When you run the script, you'll see:

```
============================================================
  SMARTY Hand Gesture Data Collection Tool
============================================================

📊 Gesture Data Collection Interface
------------------------------------------------------------

📖 INSTRUCTIONS:
1. Choose to collect NEW gesture or ADD to existing
2. Position your hand clearly in the camera
3. Press 's' to capture a sample
4. Aim for 20-30 samples per gesture
5. Vary hand position, angle, and distance
6. Press 'ESC' when done with the gesture
```

### Step 4: Get Gesture Input

Choose from menu:
- **Option 1**: Create NEW gesture
- **Option 2**: Add to EXISTING gesture
- **Option 3**: View statistics
- **Option 4**: Delete gesture

### Step 5: Camera Feed

```
Collecting Gesture: hello
Existing samples: 0
------------------------------------------------------------

📹 Camera Feed Instructions:
  • Press 's' to capture a sample
  • Press 'c' to continue (skip current frame)
  • Press 'ESC' or 'q' when done
```

**On camera, you'll see:**
- Your hand with skeleton overlay (green = joints, red = bones)
- Sample counter
- Hand detection status
- Grid overlay for framing

### Step 6: Collecting Best Samples

**DO:**
- ✅ Entire hand visible in frame
- ✅ Good lighting (avoid shadows)
- ✅ Different hand positions/angles
- ✅ Various distances from camera
- ✅ Clear, deliberate gestures
- ✅ Hold gesture for 1-2 seconds before capturing

**DON'T:**
- ❌ Partial hand visible
- ❌ Too close or too far from camera
- ❌ Poor lighting (backlit, dark)
- ❌ Blurry movement
- ❌ Same position every time
- ❌ Other hands in frame

### Step 7: Sample Guidelines

**Minimum**: 5 samples per gesture (works but not great)
**Good**: 15-20 samples per gesture
**Excellent**: 30-50 samples per gesture
**Professional**: 100+ samples per gesture

**For best results:**
- 30 samples minimum
- 10+ from different angles
- 10+ from different distances
- 10+ with slight variations

### Example Session

```
🎯 SELECT GESTURE:
📁 EXISTING GESTURES:
  (none shown - first run)

Options:
  1. Create NEW gesture
  2. Add to EXISTING gesture
  3. View statistics
  4. Delete gesture

Enter choice (1-4): 1

📝 Enter gesture name: hello

✅ Created gesture: hello

🎬 COLLECTING GESTURE: hello
   Existing samples: 0
------------------------------------------------------------

💡 The camera will open. Show the "hello" gesture:
   - Keep your hand fully visible
   - Press 's' to save each sample
   - Aim for 30 samples
   - Try different angles and distances
   - Press 'ESC' when done

✅ Collection Complete!
   New samples: 30
   Total samples: 30

🔄 Collect another gesture? (y/n): y
```

### Repeat for All Gestures

Collect at least 2-3 different gestures for a useful model.

Common gestures:
- **hello** - Wave hand
- **stop** - Open palm
- **yes** - Thumbs up
- **no** - Shake hand
- **thank_you** - Hands together
- **help** - Hands up
- **sorry** - Hand on chest

---

## 🧠 Model Training

### Step 1: Verify Your Data

Before training, check what you collected:

```bash
python collect_hand_gestures.py
# Choose option 3: View statistics
```

You should see something like:

```
📊 DATASET STATISTICS:
------------------------------------------------------------
  hello: 30 samples
  stop: 28 samples
  thank_you: 32 samples

  TOTAL: 90 samples across 3 gestures
------------------------------------------------------------
```

### Step 2: Run Training

```bash
python train_model.py
```

### Step 3: Training Process

The script will:

1. **Validate Dataset**
   - Check for gesture folders
   - Count samples
   - Warn if samples are low

2. **Load Data**
   - Read all `.npy` files
   - Extract hand landmarks
   - Normalize features (position & scale invariant)

3. **Train Model**
   - Uses 80% of data for training
   - Tests on remaining 20%
   - Shows training progress

4. **Evaluate Performance**
   - Displays overall accuracy
   - Shows per-gesture accuracy
   - Creates confusion matrix

5. **Save Model**
   - Saves to `model/gesture_model.pkl`
   - Saves metadata to `model/model_metadata.json`

### Step 4: Understanding the Output

```
======================================================================
  SMARTY Hand Gesture Model Training Script
======================================================================

🤖 Machine Learning Model Training Interface

📋 DATA REQUIREMENTS:
  • Minimum gestures: 2
  • Minimum samples per gesture: 5 (recommended: 20-50)
  • Gesture format: dataset/gesture_name/*.npy
  • Each file: 63 values (21 hand landmarks × 3 coordinates)

✅ VALIDATING DATASET...
  ✅ hello: 30 samples
  ✅ stop: 28 samples
  ✅ thank_you: 32 samples

  📊 Total samples: 90
  📊 Total gestures: 3

📂 LOADING DATA...
  Loading 'hello'... ✅ 30 samples
  Loading 'stop'... ✅ 28 samples
  Loading 'thank_you'... ✅ 32 samples

  📊 Total features per sample: 105
  📊 Total training samples: 90

🧠 TRAINING MODEL...
  Training set: 72 samples
  Test set: 18 samples

  Training Random Forest Classifier...

📊 MODEL EVALUATION
  Training Accuracy: 100.00%
  Test Accuracy: 94.44%

📋 DETAILED CLASSIFICATION REPORT:
              precision    recall  f1-score   support

       hello       1.00      0.86      0.92         7
        stop       1.00      1.00      1.00         6
  thank_you       0.86      1.00      0.92         5

    accuracy                           0.94        18
   macro avg       0.95      0.95      0.95        18
weighted avg       0.95      0.94      0.94        18

======================================================================
  ✅ TRAINING COMPLETE
======================================================================

🎯 Model Performance:
   Training Accuracy: 100.00%
   Test Accuracy: 94.44%

📊 Trained on 3 gestures:
   • hello
   • stop
   • thank_you

📁 Model Location: model/gesture_model.pkl

🚀 Next Step: Run 'python main.py' to use your trained model!
```

### Key Metrics Explained

- **Training Accuracy**: Accuracy on data used to train (usually higher)
- **Test Accuracy**: Accuracy on unseen data (more realistic)
- **Precision**: How often predictions are correct
- **Recall**: How many actual gestures were found
- **F1-Score**: Balance between precision and recall

**Good targets:**
- Test Accuracy > 85%
- Per-gesture F1 > 0.80

---

## ✅ Evaluation & Testing

### Test Your Model Immediately

After training completes:

```bash
python main.py
```

Click **"Hand Sign Mode"** and show gestures to the camera!

### Formal Testing

Check the model metadata:

```bash
cat model/model_metadata.json
```

Output shows:

```json
{
  "timestamp": "2026-03-31T10:30:45.123456",
  "gestures": ["hello", "stop", "thank_you"],
  "total_samples": 90,
  "n_features": 105,
  "model_type": "RandomForestClassifier",
  "parameters": {
    "n_estimators": 400,
    "max_depth": 30,
    "min_samples_split": 5,
    "min_samples_leaf": 2
  }
}
```

### Improvement Tips

If accuracy is below 85%:

1. **Collect more data**
   - Add 10-20 more samples per gesture
   - Vary angles and distances more
   - Ensure clear, deliberate gestures

2. **Improve gesture clarity**
   - Make gestures more distinct
   - Better lighting setup
   - Clearer hand positioning

3. **Train again**
   ```bash
   python train_model.py
   ```

---

## 🔧 Advanced Options

### Add New Gestures to Existing Model

```bash
python collect_hand_gestures.py
# Choose: 2. Add to EXISTING gesture
# Or: 1. Create NEW gesture
```

Then retrain:
```bash
python train_model.py
```

The script automatically includes all gestures in `dataset/` folder.

### Check What Model Learned

The model file is a Random Forest with:
- **400 decision trees** - Better accuracy
- **Max depth 30** - Complex pattern recognition
- **Balanced classes** - Fair treatment of all gestures

### Monitor Training

The training script shows:
- Samples per gesture
- Total features extracted (105)
- Train/test split
- Real-time accuracy metrics

### Backup Your Data

Important folders to backup:
```
dataset/           - Your collected gesture data
model/             - Trained model files
```

```bash
# Backup command
tar -czf smarty_backup.tar.gz dataset/ model/
```

---

## 🐛 Troubleshooting

### Issue: Data Collection Won't Start

**Problem**: Camera not detected
```
❌ Cannot open camera!
```

**Solution**:
```bash
# Check available cameras
ls /dev/video*

# Try with camera index
python collect_hand_gestures.py --camera 1
```

### Issue: No Hand Detected in Collection

**Problem**: Camera frames show "No hand detected"

**Solution**:
- Better lighting (avoid backlight)
- Show entire hand
- Move closer to camera
- Ensure camera is clean

### Issue: Training Fails

**Problem**: ImportError or dataset error
```
❌ No gesture folders found in 'dataset' directory!
```

**Solution**:
1. Verify data collected: `ls dataset/`
2. Check folder permissions: `chmod -R 755 dataset/`
3. Ensure `.npy` files exist: `ls dataset/hello/`

### Issue: Low Accuracy After Training

**Problem**: Test accuracy below 80%

**Solutions**:
1. Collect more samples (aim for 30+)
2. Better gesture clarity and variation
3. More distinct gestures (don't overlap too much)
4. Retrain: `python train_model.py`

### Issue: Model Not Using New Data

**Problem**: Trained on old data

**Solution**:
```bash
# Verify you're using latest model
ls -lh model/gesture_model.pkl

# Check metadata
cat model/model_metadata.json | grep timestamp

# Check gesture list
cat model/model_metadata.json | grep gestures
```

### Issue: Recognition Not Working in SMARTY

**Problem**: Gestures not recognized when running main.py

**Solution**:
1. Retrain model: `python train_model.py`
2. Check hand sign mode is selected
3. Show clear, complete hand gestures
4. Hold gesture for 5 frames (about 0.5 seconds)

---

## 📊 Performance Optimization

### For Better Model Accuracy

1. **More Data**: 30-50 samples per gesture
2. **Varied Data**: Different angles, distances, lighting
3. **Clear Gestures**: Deliberate, distinct hand positions
4. **Good Lighting**: Natural light or bright indoors
5. **Clean Camera**: Ensure camera lens is clean

### Training Time

- 90 samples: ~2-3 seconds
- 300 samples: ~5-10 seconds
- 1000+ samples: ~30-60 seconds

Depends on CPU. Use GPU acceleration for very large datasets:
(Add to train_model.py for advanced users)

### Model Size

- Typical model: 2-5 MB
- Location: `model/gesture_model.pkl`

---

## 🎓 What You've Learned

You now understand:

✅ How to collect machine learning training data
✅ Hand landmark detection and normalization
✅ Training-test split for validation
✅ Model accuracy metrics and evaluation
✅ How to iterate and improve your model

---

## 🚀 Next Steps

1. **Train your unique gestures** - Custom vocab for your use case
2. **Integrate with SMARTY** - Use your trained model
3. **Expand the gesture set** - Add more gestures over time
4. **Share models** - Train models for specific domains

---

## 📝 Command Reference

```bash
# Data Collection
python collect_hand_gestures.py

# Model Training
python train_model.py

# Test Application
python main.py

# View Statistics
python collect_hand_gestures.py  # Choose option 3

# Check Backup
tar -czf smarty_backup.tar.gz dataset/ model/
```

---

## ❓ FAQ

**Q: How many gestures do I need?**
A: Minimum 2, but 3-5 works best initially.

**Q: How many samples per gesture?**
A: Minimum 5, recommended 20-30, excellent 50+.

**Q: Can I reuse existing data?**
A: Yes! Add new gestures with: `python collect_hand_gestures.py` option 2.

**Q: How long does training take?**
A: Typically 2-10 seconds depending on sample count.

**Q: Can I use old gestures with new ones?**
A: Yes, the system automatically includes all gestures in the dataset folder.

**Q: What if accuracy is low?**
A: Collect more data with better variation and lighting.

**Q: Can multiple people train gestures?**
A: Yes, data from different people improves generalization.

---

**Happy training! Your custom gesture recognition model awaits! 🎉**
