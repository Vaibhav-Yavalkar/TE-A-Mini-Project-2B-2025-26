"""
Similarity computation for LegalMind.
Computes semantic similarity between query and indexed documents.
"""

from typing import List, Tuple

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class SimilarityEngine:
    """Cosine similarity-based retrieval."""

    def __init__(self, doc_vectors: np.ndarray):
        """
        Args:
            doc_vectors: Shape (n_docs, n_features), optionally PCA-reduced.
        """
        self.doc_vectors = doc_vectors

    def compute_similarities(self, query_vector: np.ndarray) -> np.ndarray:
        """Compute cosine similarity between query and all documents."""
        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)
        sims = cosine_similarity(query_vector, self.doc_vectors).flatten()
        return sims

    def rank(
        self,
        query_vector: np.ndarray,
        top_k: int = 10,
        min_similarity: float = 0.0,
    ) -> List[Tuple[int, float]]:
        """
        Rank documents by similarity.
        Returns list of (doc_index, score) sorted descending by score.
        """
        sims = self.compute_similarities(query_vector)
        valid = sims >= min_similarity
        indices = np.where(valid)[0]
        scores = sims[indices]
        order = np.argsort(-scores)[:top_k]
        return [(int(indices[i]), float(scores[i])) for i in order]
