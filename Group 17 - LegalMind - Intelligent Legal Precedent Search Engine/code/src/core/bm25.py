"""
BM25 retrieval for LegalMind.
Provides lexical retrieval that complements semantic similarity.
"""

import math
from collections import Counter
from typing import Dict, List

import numpy as np

from src.core.preprocessing import TextPreprocessor


class BM25Retriever:
    """Simple BM25 retriever built on top of the shared text preprocessor."""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.preprocessor = TextPreprocessor()
        self._doc_freqs: List[Counter] = []
        self._doc_lengths: np.ndarray = np.array([], dtype=float)
        self._idf: Dict[str, float] = {}
        self._avgdl: float = 0.0
        self._fitted = False

    def fit(self, texts: List[str]) -> None:
        """Fit BM25 statistics on the full document collection."""
        term_document_counts: Counter = Counter()
        doc_freqs: List[Counter] = []
        doc_lengths: List[int] = []

        for text in texts:
            tokens = self.preprocessor.tokenize(text)
            token_counts = Counter(tokens)
            doc_freqs.append(token_counts)
            doc_lengths.append(sum(token_counts.values()))
            for term in token_counts:
                term_document_counts[term] += 1

        total_docs = max(len(doc_freqs), 1)
        self._doc_freqs = doc_freqs
        self._doc_lengths = np.asarray(doc_lengths, dtype=float)
        self._avgdl = float(np.mean(self._doc_lengths)) if len(self._doc_lengths) else 0.0
        self._idf = {
            term: math.log(1.0 + ((total_docs - df + 0.5) / (df + 0.5)))
            for term, df in term_document_counts.items()
        }
        self._fitted = True

    def score(self, query: str) -> np.ndarray:
        """Return BM25 scores for the query against all indexed documents."""
        if not self._fitted:
            raise RuntimeError("BM25 retriever not fitted. Call fit() first.")

        query_terms = self.preprocessor.tokenize(query)
        if not query_terms or not self._doc_freqs:
            return np.zeros(len(self._doc_freqs), dtype=float)

        scores = np.zeros(len(self._doc_freqs), dtype=float)
        avgdl = self._avgdl or 1.0

        for term in query_terms:
            idf = self._idf.get(term)
            if idf is None:
                continue
            for idx, frequencies in enumerate(self._doc_freqs):
                term_freq = frequencies.get(term, 0)
                if term_freq <= 0:
                    continue

                doc_len = self._doc_lengths[idx] if idx < len(self._doc_lengths) else avgdl
                denominator = term_freq + self.k1 * (1.0 - self.b + self.b * (doc_len / avgdl))
                scores[idx] += idf * ((term_freq * (self.k1 + 1.0)) / denominator)

        return scores
