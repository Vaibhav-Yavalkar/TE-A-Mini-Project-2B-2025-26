# 📚 QUICK DATA COLLECTION GUIDE

## Why This Matters
- **5 samples**: Barely trainable (minimum viable)
- **20 samples**: Good recognition (what we need)
- **50 samples**: Excellent robustness (professional level)

**Current status**: 5-41 samples per gesture → Model is "learning to recognize but not confident"

---

## Quick Collection (10 minutes)

### Step 1: Open Collection Tool
```bash
python collect_hand_gestures.py
```

### Step 2: For Each of 11 Gestures

**Choose**: "Add to EXISTING gesture"

**For gesture (e.g., "hello")**:
1. Show "hello" hand position clearly
2. Press 's' to capture → *should see "✅ Sample saved"*
3. Capture **15 total samples** (just 10 more per gesture)
4. Press ESC when done

**Time per gesture**: 1-2 minutes  
**Total time**: 11 gestures × 1.5 min = 16-17 minutes

### Step 3: Retrain
```bash
python train_model.py
```
This will take 3-5 minutes.

---

## Medium Collection (30 minutes) - RECOMMENDED

### Strategy: Capture Variations

For **EACH gesture**, collect samples showing:

1. **Default Position** (5 samples)
   - Natural hand position
   - Center of frame

2. **Angle Variations** (5 samples)
   - Palm facing camera
   - Hand tilted 45° left
   - Hand tilted 45° right

3. **Distance Variations** (5 samples)
   - Close (hand fills 60% of frame)
   - Medium (hand fills 40% of frame)
   - Far (hand fills 20% of frame)

4. **Lighting Variations** (5 samples)
   - Good lighting
   - Dim lighting
   - Side lighting

**Total per gesture**: 20 samples  
**Time per gesture**: 3-4 minutes  
**Total time**: 11 × 3.5 min = 38-40 minutes

### How to Capture Correctly

```
✅ GOOD:
├─ Full hand visible
├─ Clear outline
├─ Not blurry
└─ Good contrast

❌ BAD:
├─ Fingers cut off
├─ Hand too small
├─ Motion blur
└─ Back lighting
```

---

## Excellent Collection (60 minutes) - FOR PRODUCTION

Collect 30-50 samples per gesture with:
- 8 different angles (0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°)
- 3-4 different distances
- Multiple lighting conditions
- Different hand speeds
- Different people (if multiple users)

---

## Collection Commands

### To Add More Data to Existing Gesture
```bash
python collect_hand_gestures.py
# Choose: "2. Add to EXISTING gesture"
# Choose gesture from list
# Press 's' repeatedly to capture
# Press ESC when done
```

### To Check Current Data
```bash
python collect_hand_gestures.py
# Choose: "View statistics"
# Shows samples per gesture
```

### To Delete Bad Gesture Folder
```bash
python collect_hand_gestures.py
# Choose: "4. Delete gesture"
# Choose gesture to delete
```

---

## After Collection: Retrain

```bash
python train_model.py
# Follow prompts
# Model will save automatically
```

Check the output:
- **Test Accuracy** should be higher (aim for 75%+)
- Each gesture should have similar recall

---

## Expected Improvements

| Training Data | Expected Accuracy | Recognition Quality | Speed |
|---|---|---|---|
| 5 samples | ~50-60% | 🔴 Unreliable | 90s |
| 20 samples | ~75-80% | 🟡 Good | 30-40s |
| 50 samples | ~90%+ | 🟢 Excellent | 15-20s |

---

## Tips for Better Training Data

### 1. Consistent Gesture Execution
- Use same hand shape each time
- Don't add extra flourishes
- Keep duration consistent

### 2. Good Lighting Setup
```
BEST:
├─ Bright room
├─ Natural light
├─ Avoid shadows on hand
└─ Light source in front

AVOID:
├─ Dim lighting
├─ Back lighting
├─ Shadows on hand
└─ Glare on camera
```

### 3. Camera Distance
- Sit 30-50 cm from camera
- Entire hand should be visible
- Hand should fill ~30-40% of frame

### 4. Gesture Clarity
```
HELLO ✅          HELLO ❌
├─ Fingers up     ├─ Fingers bent
├─ Palm open      ├─ Hand at angle
└─ Clear outline  └─ Partially visible
```

---

## Keyboard Controls During Collection

| Key | Action |
|-----|--------|
| **'s'** | Save current frame as sample |
| **'ESC'** | Finish with this gesture |
| **'d'** | Delete current sample (undo) |

---

## Data Quality Checklist

- ✅ Hand fully visible
- ✅ Clear hand outline
- ✅ Good lighting (no shadows)
- ✅ Consistent gesture shape
- ✅ No motion blur
- ✅ Different angles captured
- ✅ Different distances captured

---

## Troubleshooting Collection

### "No hand detected"
- **Fix**: Move hand closer to camera
- **Fix**: Improve lighting
- **Fix**: Ensure hand is fully visible

### "Sample saved but blurry"
- **Fix**: Hold hand still for 1 second before pressing 's'
- **Fix**: Improve lighting
- **Fix**: Move closer to camera

### "All samples look the same"
- **Fix**: Vary position/angle/distance for each sample
- **Fix**: Deliberately move hand between captures

---

## RECOMMENDED WORKFLOW

```
TIME: 30-40 minutes
GOAL: Collect 20 samples per gesture

1. Open collection tool (2 min)
   python collect_hand_gestures.py

2. For each gesture (3 min each × 11):
   - Add to existing
   - Show variations
   - Capture 20 samples
   - ESC to finish

3. Verify count (1 min)
   python collect_hand_gestures.py
   → View statistics
   → Check all gestures have 20+

4. Retrain model (5 min)
   python train_model.py
   
5. Test (2 min)
   python test_sign_recognition.py

TOTAL: ~45 minutes → Recognition ↑50-70%
```

Try this and your recognition will improve dramatically!
