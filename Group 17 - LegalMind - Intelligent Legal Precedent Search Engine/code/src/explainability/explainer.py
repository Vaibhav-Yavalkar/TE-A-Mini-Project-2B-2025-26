"""
Explainability helpers for LegalMind.
Uses LIME when available and falls back to transparent overlap-based explanations.
"""

import re
from typing import Any, Dict, List

try:
    import numpy as np
    from lime.lime_text import LimeTextExplainer
except ImportError:
    LimeTextExplainer = None
    np = None


def _tokenize(text: str) -> List[str]:
    """Lightweight tokenizer used for fallback explanations."""
    if not isinstance(text, str):
        return []
    return re.findall(r"\b[a-z0-9]+\b", text.lower())


def build_overlap_explanation(query: str, target_case_text: str, max_features: int = 5) -> List[Dict[str, Any]]:
    """Fallback explanation when LIME is unavailable."""
    query_terms = _tokenize(query)
    case_terms = set(_tokenize(target_case_text))
    if not query_terms or not case_terms:
        return []

    ranked_terms: List[str] = []
    for term in query_terms:
        if term in case_terms and term not in ranked_terms:
            ranked_terms.append(term)
        if len(ranked_terms) >= max_features:
            break

    return [
        {
            "term": term,
            "weight": round(1.0 - (index * 0.1), 3),
            "direction": "supports_match",
        }
        for index, term in enumerate(ranked_terms)
    ]


class ResultExplainer:
    """
    Provides interpretability via LIME for why a retrieved case matched the query.
    Falls back gracefully when LIME is not installed.
    """

    def __init__(self, tfidf_vectorizer, doc_matrix):
        self.vectorizer = tfidf_vectorizer
        self.doc_matrix = doc_matrix
        self.explainer = (
            LimeTextExplainer(class_names=["Not Relevant", "Relevant"])
            if LimeTextExplainer is not None
            else None
        )

    def _similarity_predictor_factory(self, target_text_vector: np.ndarray):
        """Return a classifier-like predictor required by LIME."""

        def similarity_predict(texts):
            from sklearn.metrics.pairwise import cosine_similarity

            transformed = self.vectorizer.transform(texts).toarray()
            similarities = cosine_similarity(transformed, target_text_vector).flatten()
            similarities = np.clip(similarities, 0, 1)
            return np.vstack([1 - similarities, similarities]).T

        return similarity_predict

    def explain_similarity(self, query: str, target_case_text: str, num_features: int = 5) -> List[Dict[str, Any]]:
        """Explain the similarity between the original query and the target case."""
        if self.explainer is None or np is None or self.vectorizer is None:
            return build_overlap_explanation(query, target_case_text, max_features=num_features)

        try:
            target_vec = self.vectorizer.transform([target_case_text]).toarray()
            predict_fn = self._similarity_predictor_factory(target_vec)
            explanation = self.explainer.explain_instance(
                text_instance=query,
                classifier_fn=predict_fn,
                num_features=num_features,
                labels=[1],
            )
            pairs = explanation.as_list(label=1)
            return [
                {
                    "term": term,
                    "weight": round(float(weight), 4),
                    "direction": "supports_match" if float(weight) >= 0 else "against_match",
                }
                for term, weight in pairs
            ]
        except Exception:
            return build_overlap_explanation(query, target_case_text, max_features=num_features)
