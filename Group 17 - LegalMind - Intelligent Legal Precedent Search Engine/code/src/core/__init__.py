"""Core ML pipeline for LegalMind."""

from .preprocessing import TextPreprocessor
from .feature_extraction import TfidfExtractor
from .dimensionality_reduction import PCAReducer
from .similarity import SimilarityEngine

__all__ = [
    "TextPreprocessor",
    "TfidfExtractor",
    "PCAReducer",
    "SimilarityEngine",
]
