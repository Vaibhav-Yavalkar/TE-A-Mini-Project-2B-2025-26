import cv2
import mediapipe as mp
import numpy as np
import logging
import time
import threading
from collections import deque
from queue import Queue
from model_loader import load_model, get_label_map

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

model = load_model()

mp_hands = mp.solutions.hands

# ==== GLOBAL CAMERA SESSION ====
camera_session = None
session_lock = threading.Lock()

# ==== IMPROVED PREDICTION SYSTEM ====
prediction_history = deque(maxlen=5)  # Keep last 5 predictions for voting
gesture_queue = Queue()  # Queue to store all detected gestures


# ==== PERSISTENT CAMERA SESSION CLASS ====
class CameraSession:
    """Manages a persistent camera and MediaPipe session for continuous gesture recognition"""
    
    def __init__(self):
        self.cap = None
        self.hands = None
        self.is_running = False
        self.gesture_queue = Queue()  # Queue to store all detected gestures
        self.gesture_lock = threading.Lock()
        self.last_confirmed_gesture = None  # Track last gesture to avoid duplicates
        self.last_gesture_time = 0  # Track time of last gesture
        
        
    def open(self):
        """Open camera and initialize MediaPipe"""
        try:
            # Initialize camera
            self.cap = cv2.VideoCapture(0)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            if not self.cap.isOpened():
                logger.error("❌ Camera not accessible")
                return False
            
            # Initialize MediaPipe hands
            self.hands = mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
            logger.info("✅ Camera session opened")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error opening camera: {e}")
            return False
    
    def close(self):
        """Close camera and cleanup resources"""
        try:
            self.is_running = False
            if self.cap:
                self.cap.release()
            if self.hands:
                self.hands.close()
            cv2.destroyAllWindows()
            time.sleep(0.5)
            logger.info("✅ Camera session closed")
        except Exception as e:
            logger.error(f"❌ Error closing camera: {e}")
    
    def get_gesture(self):
        """Get all detected gestures from queue (thread-safe)
        
        Returns:
            list: List of tuples [(gesture_name, confidence), ...] or empty list
        """
        gestures = []
        while not self.gesture_queue.empty():
            try:
                gesture, confidence = self.gesture_queue.get_nowait()
                gestures.append((gesture, confidence))
            except:
                break
        return gestures
    
    def run_camera_loop(self):
        """Keep camera running and detecting gestures continuously"""
        self.is_running = True
        logger.info("📹 Camera loop started")
        
        try:
            while self.is_running:
                ret, frame = self.cap.read()
                if not ret:
                    logger.warning("⚠️ Failed to read frame")
                    continue
                
                frame = cv2.flip(frame, 1)
                h, w, c = frame.shape
                img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = self.hands.process(img)
                
                text = "No Hand Detected"
                confidence_text = ""
                
                # Process detected hands
                if result.multi_hand_landmarks:
                    for hand_landmarks in result.multi_hand_landmarks:
                        data = []
                        for lm in hand_landmarks.landmark:
                            data.extend([lm.x, lm.y, lm.z])
                        
                        if len(data) == 63:
                            try:
                                normalized_data = normalize_landmarks(data)
                                
                                if normalized_data is not None:
                                    label_map = get_label_map()
                                    
                                    if hasattr(model, 'predict_proba'):
                                        probs = model.predict_proba([normalized_data])[0]
                                        pred_index = np.argmax(probs)
                                        confidence = probs[pred_index]
                                        numeric_label = model.classes_[pred_index]
                                        pred_label = label_map.get(numeric_label, str(numeric_label))
                                    else:
                                        numeric_label = model.predict([normalized_data])[0]
                                        pred_label = label_map.get(numeric_label, str(numeric_label))
                                    
                                    # Add to history
                                    prediction_history.append((pred_label, confidence))
                                    
                                    # Get consensus
                                    consensus_pred, avg_confidence = get_prediction_with_voting()
                                    
                                    text = f"Gesture: {pred_label} ({confidence*100:.1f}%)"
                                    if consensus_pred:
                                        confidence_text = f"Consensus: {consensus_pred} ({avg_confidence*100:.1f}%)"
                                        
                                        # Store gesture if confident enough
                                        if avg_confidence > 0.50:
                                            current_time = time.time()
                                            # Add gesture if it's different from last one or enough time has passed
                                            if (self.last_confirmed_gesture != consensus_pred or 
                                                current_time - self.last_gesture_time > 2.0):  # 2 second cooldown
                                                self.gesture_queue.put((consensus_pred, avg_confidence))
                                                self.last_confirmed_gesture = consensus_pred
                                                self.last_gesture_time = current_time
                                                logger.info(f"✅ Gesture queued: {consensus_pred} ({avg_confidence*100:.1f}%)")
                                    else:
                                        confidence_text = f"Confidence: {confidence*100:.1f}%"
                                    
                            except Exception as e:
                                logger.error(f"❌ Prediction error: {e}")
                
                # Draw UI
                cv2.putText(frame, text, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                cv2.putText(frame, confidence_text, (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
                cv2.putText(frame, f"Frames: {len(prediction_history)}/5", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 1)
                cv2.putText(frame, "Close window to stop", (10, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 1)
                
                # Display
                cv2.imshow("SmartSign Continuous Recognition", frame)
                
                # Check for window closure
                if cv2.getWindowProperty("SmartSign Continuous Recognition", cv2.WND_PROP_VISIBLE) < 1:
                    logger.info("User closed camera window")
                    self.is_running = False
                    break
                
                if cv2.waitKey(1) & 0xFF == 27:  # ESC
                    logger.info("User pressed ESC")
                    self.is_running = False
                    break
                    
        except Exception as e:
            logger.error(f"❌ Camera loop error: {e}")
        finally:
            self.is_running = False


def normalize_landmarks(landmarks):
    """
    Advanced hand landmark normalization for robust recognition.
    Matches the training normalization exactly.
    
    Args:
        landmarks: List of hand landmarks [x, y, z, x, y, z, ...] or (21, 3) array
    
    Returns:
        Normalized landmarks with additional distance features
    """
    landmarks = np.array(landmarks)
    
    # Handle both formats: flattened (63,) and reshaped (21, 3)
    if landmarks.shape == (21, 3):
        points = landmarks
    elif landmarks.shape == (63,) or (len(landmarks) == 63 and landmarks.ndim == 1):
        points = landmarks.reshape(21, 3)
    else:
        return None
    
    # Use wrist (point 0) as reference
    wrist = points[0]
    
    # Step 1: Translate to origin (position invariance)
    normalized = points - wrist
    
    # Step 2: Scale by hand size (scale invariance)
    middle_finger_tip = points[12]  # Middle finger tip
    hand_size = np.linalg.norm(middle_finger_tip - wrist) + 1e-6
    normalized = normalized / hand_size
    
    # Step 3: Additional normalization by max distance
    max_distance = np.max(np.linalg.norm(normalized, axis=1)) + 1e-6
    normalized = normalized / max_distance
    
    # Step 4: Add inter-point distances for better feature extraction
    distances = []
    for i in range(21):
        for j in range(i+1, min(i+5, 21)):  # Connected points
            dist = np.linalg.norm(normalized[i] - normalized[j])
            distances.append(dist)
    
    # Combine normalized points with distance features
    features = np.concatenate([normalized.flatten(), distances])
    return features


def get_prediction_with_voting():
    """
    Get prediction with temporal voting for stability.
    Uses last 5 predictions to avoid single-frame errors.
    """
    if not prediction_history:
        return None, 0.0
    
    # Get most common prediction weighted by confidence
    predictions = list(prediction_history)
    freq = {}
    for pred, conf in predictions:
        freq[pred] = freq.get(pred, 0) + (conf ** 2)  # Square confidence for emphasis
    
    if freq:
        best_pred = max(freq.items(), key=lambda x: x[1])
        return best_pred[0], best_pred[1] / len(predictions)
    
    return None, 0.0


def run_gesture_once():
    """
    Capture a single gesture from camera and return the recognized gesture.
    
    Returns:
        str: Gesture name if recognized with high confidence, None otherwise
    """
    if model is None:
        logger.error("🔴 Model not loaded - cannot recognize gestures")
        return None
    
    # Create fresh MediaPipe hands detector for this session
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )
    
    cap = cv2.VideoCapture(0)
    
    # Set camera properties for faster frame capture
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer
    cap.set(cv2.CAP_PROP_FPS, 30)

    if not cap.isOpened():
        logger.error("❌ Camera not accessible")
        logger.error("   Check if camera is connected and accessible")
        logger.error("   Try: ls /dev/video*")
        hands.close()  # Release MediaPipe resources
        return None

    logger.info("📹 Camera opened - show gesture to camera")
    gesture_found = None
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.warning("⚠️ Failed to read frame from camera")
                break

            frame = cv2.flip(frame, 1)
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(img)

            text = "No Hand Detected"
            confidence_text = ""

            if result.multi_hand_landmarks:
                for hand_landmarks in result.multi_hand_landmarks:
                    data = []

                    for lm in hand_landmarks.landmark:
                        data.extend([lm.x, lm.y, lm.z])

                    if len(data) == 63:
                        try:
                            # ✨ NORMALIZE landmarks for position/scale invariance
                            normalized_data = normalize_landmarks(data)
                            
                            if normalized_data is not None:
                                # Get prediction probabilities
                                label_map = get_label_map()
                                confidence = 0.7  # Default confidence
                                
                                if hasattr(model, 'predict_proba'):
                                    probs = model.predict_proba([normalized_data])[0]
                                    pred_index = np.argmax(probs)
                                    confidence = probs[pred_index]
                                    numeric_label = model.classes_[pred_index]
                                    # Convert numeric label to gesture name using label_map
                                    pred_label = label_map.get(numeric_label, str(numeric_label))
                                else:
                                    # Fallback for older model format
                                    numeric_label = model.predict([normalized_data])[0]
                                    pred_label = label_map.get(numeric_label, str(numeric_label))
                                
                                # Add to history for voting
                                prediction_history.append((pred_label, confidence))
                                
                                # Get consensus prediction
                                consensus_pred, avg_confidence = get_prediction_with_voting()
                                
                                text = f"Gesture: {pred_label} ({confidence*100:.1f}%)"
                                if consensus_pred:
                                    confidence_text = f"Consensus: {consensus_pred} ({avg_confidence*100:.1f}%)"
                                else:
                                    confidence_text = f"Confidence: {confidence*100:.1f}%"

                                # ✨ IMPROVED: Balanced recognition thresholds
                                # Requires: 3+ frames + 50% consensus confidence
                                # More lenient than before: 5 frames + 75% requirement
                                if (len(prediction_history) >= 3 and 
                                    avg_confidence > 0.50 and 
                                    consensus_pred):
                                    logger.info(f"✅ CONFIRMED Gesture: {consensus_pred} ({avg_confidence*100:.1f}%)")
                                    gesture_found = consensus_pred
                                    break
                                elif confidence > 0.50:
                                    logger.debug(f"📊 Detecting: {pred_label} ({confidence*100:.1f}% - frames: {len(prediction_history)}/3)")

                        except Exception as e:
                            logger.error(f"❌ Prediction error: {type(e).__name__}: {e}")

            # ================= DRAW TEXT =================
            cv2.putText(frame, text, (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (0, 0, 255), 2)

            cv2.putText(frame, confidence_text, (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                        (255, 0, 0), 2)
            
            # Show frame count from history
            frame_count = len(prediction_history)
            cv2.putText(frame, f"Frames: {frame_count}/5", (10, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (255, 255, 0), 1)
            
            cv2.putText(frame, "Press ESC to exit", (10, frame.shape[0] - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (0, 255, 0), 1)

            # Show camera
            cv2.imshow("SmartSign Camera", frame)

            # ESC to exit
            if cv2.waitKey(1) & 0xFF == 27:
                logger.info("User closed camera window")
                break
            
            # Exit if gesture found
            if gesture_found:
                break

    except Exception as e:
        logger.error(f"❌ Error during gesture recognition: {type(e).__name__}: {e}")
    finally:
        # Properly release all resources
        cap.release()
        hands.close()  # Close MediaPipe hands detector
        cv2.destroyAllWindows()
        time.sleep(0.5)  # Give system time to release camera
        prediction_history.clear()  # Clear prediction history for next session
        
    return gesture_found


def start_continuous_recognition(callback=None):
    """
    Start continuous gesture recognition with persistent camera.
    Camera stays open and recognizes gestures until user closes window.
    
    Args:
        callback: Optional callback function(gesture_name, confidence) called when gesture detected
    """
    global camera_session
    
    if model is None:
        logger.error("🔴 Model not loaded - cannot recognize gestures")
        return None
    
    with session_lock:
        # Close any existing session
        if camera_session and camera_session.is_running:
            logger.warning("⚠️ Camera already running")
            return
        
        # Create new session
        camera_session = CameraSession()
        if not camera_session.open():
            logger.error("❌ Failed to open camera")
            return
    
    # Run camera loop in background thread
    def camera_thread():
        camera_session.run_camera_loop()
        
        # Cleanup when loop ends
        with session_lock:
            if camera_session:
                camera_session.close()
    
    thread = threading.Thread(target=camera_thread, daemon=False)
    thread.start()
    
    logger.info("✅ Continuous camera recognition started")
    return camera_session


def get_detected_gesture():
    """
    Get all detected gestures from continuous recognition queue.
    Returns all gestures accumulated since last call.
    
    Returns:
        list: List of tuples [(gesture_name, confidence), ...] or empty list
    """
    global camera_session
    
    with session_lock:
        if camera_session:
            return camera_session.get_gesture()
    
    return []


def stop_continuous_recognition():
    """Stop the continuous camera recognition and close window"""
    global camera_session
    
    with session_lock:
        if camera_session:
            camera_session.close()
            camera_session = None
    
    prediction_history.clear()
    logger.info("✅ Continuous recognition stopped")
