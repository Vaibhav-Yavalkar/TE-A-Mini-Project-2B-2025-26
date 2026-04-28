#!/usr/bin/env python3
"""
Fix dataset format inconsistencies
Converts all samples to (63,) format for consistency
"""

import numpy as np
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def fix_dataset_format():
    """Fix all inconsistent data formats in dataset"""
    dataset_path = Path("dataset")
    
    if not dataset_path.exists():
        logger.error("Dataset folder not found")
        return False
    
    gestures = sorted([d for d in dataset_path.iterdir() if d.is_dir()])
    files_fixed = 0
    
    logger.info("Scanning dataset for format issues...\n")
    
    for gesture_dir in gestures:
        samples = list(gesture_dir.glob("*.npy"))
        
        if not samples:
            logger.warning(f"⚠️  {gesture_dir.name}: No samples (skipped)")
            continue
        
        # Check first sample to determine current format
        first_sample = np.load(samples[0])
        current_shape = first_sample.shape
        
        logger.info(f"Processing {gesture_dir.name}: {len(samples)} samples")
        
        # Check if format conversion is needed
        if current_shape == (21, 3):
            logger.info(f"   └─ Converting from (21,3) to (63,) format...")
            
            for sample_file in samples:
                data = np.load(sample_file)
                
                if data.shape == (21, 3):
                    # Flatten 21x3 to 63
                    flattened = data.flatten()
                    np.save(sample_file, flattened)
                    files_fixed += 1
            
            logger.info(f"   └─ ✅ Fixed {len(samples)} samples")
        
        elif current_shape == (63,):
            logger.info(f"   └─ ✅ Already in correct (63,) format")
        
        else:
            logger.warning(f"   └─ ⚠️  Unknown format: {current_shape} (SKIPPED)")
    
    logger.info(f"\n✅ Fixed {files_fixed} files to consistent format (63,)")
    return True

if __name__ == "__main__":
    fix_dataset_format()
