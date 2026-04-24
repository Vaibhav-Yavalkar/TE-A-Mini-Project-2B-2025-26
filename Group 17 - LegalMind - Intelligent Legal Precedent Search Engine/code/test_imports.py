#!/usr/bin/env python
"""Quick test to verify all modules import correctly."""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    print("Testing imports...")
    
    # Test app imports
    print("  Checking app.py functions...")
    from app import _escape_html, _safe_int, _safe_value
    print("    ✅ app.py helper functions OK")
    
    # Test data loader
    print("  Checking data loader...")
    from src.data.loader import LegalDatasetLoader
    print("    ✅ LegalDatasetLoader OK")
    
    # Test search engine
    print("  Checking search engine...")
    from src.retrieval import SearchEngine
    print("    ✅ SearchEngine OK")
    
    # Test instantiation
    print("  Creating SearchEngine instance...")
    engine = SearchEngine()
    print("    ✅ SearchEngine instantiated OK")
    
    print("\n✅ All imports successful!")
    sys.exit(0)
    
except Exception as e:
    print(f"\n❌ Import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
