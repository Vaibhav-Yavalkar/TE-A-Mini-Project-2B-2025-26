"""Build search index offline (for faster first load)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.retrieval import SearchEngine

if __name__ == "__main__":
    print("Building LegalMind search index...")
    engine = SearchEngine(use_cache=True)
    engine.index(force_rebuild=True)
    print("Index built successfully.")
