"""
TF-IDF feature extraction for LegalMind.
Transforms legal text into numerical feature vectors.
"""

from pathlib import Path
from typing import List, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from src.config import get_config
from src.core.preprocessing import TextPreprocessor


class TfidfExtractor:
    """TF-IDF feature extractor for legal documents."""

    def __init__(self):
        self.config = get_config()
        self.preprocessor = TextPreprocessor()
        self._vectorizer: Optional[TfidfVectorizer] = None

    def fit(self, texts: List[str]) -> np.ndarray:
        """Fit vectorizer on corpus and return document-term matrix."""
        cleaned = [self.preprocessor.preprocess_for_tfidf(t) for t in texts]
        max_features = self.config.get("tfidf.max_features", 10000)
        min_df = self.config.get("tfidf.min_df", 2)
        max_df = self.config.get("tfidf.max_df", 0.95)
        sublinear_tf = self.config.get("tfidf.sublinear_tf", True)
        ngram_range = tuple(self.config.get("preprocessing.ngram_range", [1, 2]))

        self._vectorizer = TfidfVectorizer(
            max_features=max_features,
            min_df=min_df,
            max_df=max_df,
            sublinear_tf=sublinear_tf,
            use_idf=True,
            ngram_range=ngram_range,
        )
        X = self._vectorizer.fit_transform(cleaned)
        return X

    def transform(self, texts: List[str]) -> np.ndarray:
        """Transform new texts to TF-IDF vectors."""
        if self._vectorizer is None:
            raise RuntimeError("Vectorizer not fitted. Call fit() first.")
        cleaned = [self.preprocessor.preprocess_for_tfidf(t) for t in texts]
        return self._vectorizer.transform(cleaned)

    def transform_single(self, text: str) -> np.ndarray:
        """Transform a single query to TF-IDF vector."""
        return self.transform([text])

    def save(self, path: Path) -> None:
        """Persist vectorizer (joblib)."""
        import joblib
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self._vectorizer, path)

    def load(self, path: Path) -> None:
        """Load vectorizer from disk."""
        import joblib
        self._vectorizer = joblib.load(path)
