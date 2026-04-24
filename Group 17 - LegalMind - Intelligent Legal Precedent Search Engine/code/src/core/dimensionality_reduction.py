"""
PCA dimensionality reduction for LegalMind.
Reduces high-dimensional TF-IDF space for efficient similarity computation.
"""

from pathlib import Path
from typing import Optional

import numpy as np
from sklearn.decomposition import PCA

from src.config import get_config


class PCAReducer:
    """PCA-based dimensionality reduction."""

    def __init__(self):
        self.config = get_config()
        self._model: Optional[PCA] = None
        self._fitted = False

    def fit(self, X: np.ndarray) -> np.ndarray:
        """Fit PCA and transform data."""
        n_components = self.config.get("pca.n_components", 200)
        random_state = self.config.get("pca.random_state", 42)

        if n_components == "auto" or (isinstance(n_components, str) and "auto" in str(n_components).lower()):
            self._model = PCA(n_components=0.95, random_state=random_state)
        else:
            n = min(n_components, X.shape[0], X.shape[1])
            self._model = PCA(n_components=n, random_state=random_state)

        X_reduced = self._model.fit_transform(X)
        self._fitted = True
        return X_reduced

    def transform(self, X: np.ndarray) -> np.ndarray:
        """Transform data using fitted PCA."""
        if not self._fitted or self._model is None:
            raise RuntimeError("PCA not fitted. Call fit() first.")
        return self._model.transform(X)

    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        """Fit and transform in one step."""
        return self.fit(X)

    def save(self, path: Path) -> None:
        """Persist PCA model."""
        import joblib
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self._model, path)

    def load(self, path: Path) -> None:
        """Load PCA model from disk."""
        import joblib
        self._model = joblib.load(path)
        self._fitted = True
