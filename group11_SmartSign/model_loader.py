import pickle
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Global label map for converting numeric predictions to gesture names
global_label_map = {}

def load_model():
    """
    Load the gesture recognition model with label map.
    
    Returns:
        Loaded model or None if failed
        
    Raises:
        SystemExit: If model file is not found
    """
    global global_label_map
    
    # Use __file__ to get absolute path relative to this script's location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(script_dir, "model", "gesture_model.pkl")

    if not os.path.exists(path):
        logger.error(f"❌ Model not found at: {path}")
        logger.error(f"   Script location: {script_dir}")
        logger.error("   Please train the model first using: train_model.py")
        return None

    try:
        logger.info(f"📦 Loading gesture model from: {path}")
        with open(path, "rb") as f:
            loaded_data = pickle.load(f)
        
        # Handle both old format (just model) and new format (dict with model + label_map)
        if isinstance(loaded_data, dict):
            model = loaded_data.get('model')
            label_map = loaded_data.get('label_map', {})
            global_label_map = label_map  # Store globally for use in sign_recognition
            logger.info(f"✅ Model loaded with {len(label_map)} gestures: {list(label_map.values())}")
        else:
            model = loaded_data
            logger.info("✅ Model loaded successfully")
        
        return model
    except Exception as e:
        logger.error(f"❌ Error loading model: {e}")
        logger.error("   The model file may be corrupted")
        return None

def get_label_map():
    """Get the label map for converting numeric predictions to gesture names."""
    return global_label_map