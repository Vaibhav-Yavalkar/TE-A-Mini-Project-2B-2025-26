# 🚀 SMARTY Custom Model Training - Quick Start

Train your own hand gesture recognition model in 3 simple steps!

---

## 📋 Overview

SMARTY now includes professional tools to:
- ✅ Collect custom hand gesture data
- ✅ Train a machine learning model
- ✅ Apply your trained model to live recognition

---

## ⚡ 3-Step Training Workflow

### Step 1: Collect Gesture Data
```bash
python collect_hand_gestures.py
```

**This will:**
1. Open an interactive menu
2. Guide you to create gesture folders
3. Capture hand gestures via webcam
4. Save training data as `.npy` files

**Example gestures to collect:**
- hello (wave hand)
- stop (open palm)
- yes (thumbs up)
- no (shake hand)
- thank_you (hands together)

**Target:** 20-30 samples per gesture minimum

### Step 2: Train Your Model
```bash
python train_model.py
```

**This will:**
1. Validate your collected data
2. Normalize hand landmarks
3. Train a Random Forest classifier
4. Show accuracy metrics
5. Save model to `model/gesture_model.pkl`

**Expected output:**
```
✅ Training Accuracy: 95-100%
✅ Test Accuracy: 85-98%
✅ Model saved successfully
```

### Step 3: Use Your Model
```bash
python main.py
```

Click **"Hand Sign Mode"** and your custom gestures will be recognized!

---

## 📊 What Each Tool Does

### collect_hand_gestures.py
Professional data collection interface with:
- 📹 Real-time hand detection (MediaPipe)
- 🎯 Visual hand skeleton overlay
- 💾 Automatic data normalization
- 📝 Collection metadata tracking
- 🔄 Menu system for managing gestures

### train_model.py
Enterprise-grade training with:
- 📂 Automatic data validation
- 🧠 Advanced hand landmark normalization
- 🤖 Random Forest classifier (400 trees, depth 30)
- 📊 Train/test split evaluation
- 📈 Per-gesture accuracy metrics
- 💾 Model & metadata saving

### MODEL_TRAINING_GUIDE.md
Complete reference guide covering:
- System requirements
- Step-by-step collection instructions
- Training workflow
- Evaluation & troubleshooting
- Advanced tips

---

## 💡 Pro Tips

### Best Collection Practices

✅ **DO:**
- Good lighting (natural light preferred)
- Show full hand in frame
- Capture from multiple angles
- Include different distances
- 30+ samples per gesture

❌ **DON'T:**
- Poor lighting (backlit, dark)
- Partial hands
- Same angle every time
- Too close or too far
- Less than 20 samples

### Training Success

- **Minimum**: 5 samples per gesture
- **Good**: 20-30 samples per gesture
- **Excellent**: 50+ samples per gesture
- **Professional**: 100+ samples per gesture

### Model Performance

Typical accuracy ranges:
- **80-90%**: Good for personal use
- **90-95%**: Great for most applications
- **95%+**: Excellent, production-ready

---

## 📁 File Structure

After training, you'll have:

```
/home/mahesh/AKG/
├── dataset/                          # Your training data
│   ├── gesture_name/
│   │   ├── 0.npy
│   │   ├── 1.npy
│   │   └── metadata.json
│   └── ...
│
├── model/
│   ├── gesture_model.pkl            # Trained model (2-5 MB)
│   └── model_metadata.json          # Model info & parameters
│
├── collect_hand_gestures.py         # Data collection tool
├── train_model.py                   # Training script
├── main.py                          # Application using model
└── MODEL_TRAINING_GUIDE.md          # Full documentation
```

---

## 🔄 Workflow Options

### Scenario 1: Train from Scratch
```bash
# 1. Collect NEW gestures
python collect_hand_gestures.py
# → Choose: "1. Create NEW gesture"

# 2. Train the model
python train_model.py

# 3. Use in SMARTY
python main.py
```

### Scenario 2: Add More Gestures
```bash
# 1. Add to existing gestures
python collect_hand_gestures.py
# → Choose: "2. Add to EXISTING gesture"

# 2. Retrain (includes old + new data)
python train_model.py

# 3. Use updated model
python main.py
```

### Scenario 3: Start Over
```bash
# 1. Delete all data
rm -rf dataset model/gesture_model.pkl

# 2. Collect fresh data
python collect_hand_gestures.py

# 3. Train new model
python train_model.py

# 4. Use in SMARTY
python main.py
```

---

## ✅ Testing After Training

```bash
# Run SMARTY
python main.py

# 1. Click "Hand Sign Mode" button
# 2. Show your trained gestures to camera
# 3. See recognition in real-time
# 4. Hear TTS feedback for each gesture
```

Real-time feedback:
- Shows detected gesture name
- Shows confidence percentage
- Executes associated actions
- Provides audio confirmation

---

## 🐛 Troubleshooting Quick Links

### Collection Issues
- Camera not detected? → See MODEL_TRAINING_GUIDE.md "Issue: Camera won't start"
- No hand detected? → Improve lighting, show full hand

### Training Issues
- Training fails? → Run `ls dataset/` to verify data exists
- No gestures found? → Ensure `.npy` files in `dataset/gesture_name/`

### Recognition Issues
- Low accuracy? → Collect more samples (30+ per gesture)
- Model not used? → Retrain with `python train_model.py`

### Full Troubleshooting Guide
See: [MODEL_TRAINING_GUIDE.md](MODEL_TRAINING_GUIDE.md#-troubleshooting)

---

## 📈 Expected Results

### With Good Data Collection

| Samples | Accuracy | Quality |
|---------|----------|---------|
| 5-10    | 60-75%   | Basic   |
| 10-20   | 75-85%   | Good    |
| 20-40   | 85-95%   | Great   |
| 40+     | 95%+     | Excellent |

### Training Speed

- 50 samples: ~1-2 seconds
- 100 samples: ~3-5 seconds
- 300+ samples: ~10-20 seconds

(Times vary by hardware)

---

## 🎯 Next Steps

1. **Run collector**: `python collect_hand_gestures.py`
2. **Collect gestures**: Aim for 3-5 different gestures, 20-30 samples each
3. **Train model**: `python train_model.py`
4. **Test**: `python main.py` → Hand Sign Mode
5. **Iterate**: Collect more data → Retrain → Improve accuracy

---

## 📚 Learn More

- **Full Guide**: [MODEL_TRAINING_GUIDE.md](MODEL_TRAINING_GUIDE.md)
- **System**: Random Forest classifier with 400 decision trees
- **Features**: 105-dimensional hand landmark vectors with normalization
- **Evaluation**: 80/20 train-test split for unbiased accuracy estimation

---

## ⚙️ System Requirements

- Python 3.7+
- Webcam (any USB or built-in)
- 4GB RAM minimum (8GB recommended)
- ~500MB disk space for data

All dependencies in `requirements.txt`:
```bash
pip install -r requirements.txt
```

---

## 🎓 What You're Learning

By doing this, you'll understand:

✅ Machine learning training pipeline
✅ Computer vision hand detection
✅ Feature engineering (landmark normalization)
✅ Model evaluation & accuracy metrics
✅ Train-test split methodology
✅ Hyperparameter tuning basics

---

## 🚀 You're Ready!

**Start training your custom model now:**

```bash
python collect_hand_gestures.py
```

Your personalized SMARTY gesture recognition awaits! 🎉

---

**Questions?** Check [MODEL_TRAINING_GUIDE.md](MODEL_TRAINING_GUIDE.md) for detailed help.
