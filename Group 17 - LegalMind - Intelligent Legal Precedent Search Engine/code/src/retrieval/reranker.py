"""Optional learned relevance reranker for LegalMind."""

import math
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "he", "in", "is", "it", "its", "of", "on", "that", "the",
    "to", "was", "were", "will", "with", "this", "these", "those",
    "case", "matter", "legal", "issue", "issues", "court",
}

FEATURE_COLUMNS = [
    "hybrid_similarity",
    "cosine_similarity",
    "bm25_score",
    "law_overlap",
    "topic_bonus",
    "connection_bonus",
    "citation_bonus",
    "authority_score",
    "pagerank",
    "in_degree",
    "citation_count_log",
    "text_length_log",
    "term_overlap_ratio",
    "term_overlap_count",
    "topic_overlap",
    "candidate_law_count",
]


def _safe_text(value: Any, default: str = "") -> str:
    """Return text or default for empty-like values."""
    if value is None:
        return default
    try:
        if isinstance(value, float) and math.isnan(value):
            return default
    except (TypeError, ValueError):
        pass

    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "not available"}:
        return default
    return text


def _safe_float(value: Any, default: float = 0.0) -> float:
    """Safely convert mixed dataset values to float."""
    if value is None:
        return default
    try:
        if isinstance(value, float) and math.isnan(value):
            return default
    except (TypeError, ValueError):
        return default

    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "not available"}:
        return default

    match = re.search(r"-?\d+(?:\.\d+)?", text)
    if not match:
        return default

    try:
        return float(match.group(0))
    except (TypeError, ValueError):
        return default


def normalize_law_label(value: Any) -> str:
    """Normalize one law section label."""
    text = _safe_text(value, "")
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text).strip(" ,;")
    text = re.sub(r"^section\s+", "Section ", text, flags=re.IGNORECASE)
    text = re.sub(r"^sec\.?\s+", "Section ", text, flags=re.IGNORECASE)
    return text[:1].upper() + text[1:] if text else ""


def parse_law_sections(value: Any) -> List[str]:
    """Convert raw law section text or list into normalized labels."""
    if isinstance(value, list):
        raw_sections = value
    else:
        raw_sections = re.split(r",|;", str(value))

    sections = []
    for raw in raw_sections:
        cleaned = normalize_law_label(raw)
        if cleaned and cleaned not in sections:
            sections.append(cleaned)
    return sections


def tokenize_text(text: str) -> List[str]:
    """Tokenize and lightly normalize text for overlap features."""
    cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", _safe_text(text, "").lower())
    return [token for token in cleaned.split() if token and token not in STOPWORDS]


def build_query_text_from_row(row: Any) -> str:
    """Build a query-like text representation from one dataset row."""
    parts = [
        _safe_text(getattr(row, "get", lambda *_: "")("case_summary", ""), ""),
        _safe_text(getattr(row, "get", lambda *_: "")("key_issues", ""), ""),
        _safe_text(getattr(row, "get", lambda *_: "")("legal_topic", ""), ""),
        _safe_text(getattr(row, "get", lambda *_: "")("law_sections", ""), ""),
    ]
    joined = " ".join(part for part in parts if part)
    return re.sub(r"\s+", " ", joined).strip()


def build_candidate_text(row: Any) -> str:
    """Build the candidate-side text used for overlap features."""
    parts = [
        _safe_text(getattr(row, "get", lambda *_: "")("case_summary", ""), ""),
        _safe_text(getattr(row, "get", lambda *_: "")("key_issues", ""), ""),
        _safe_text(getattr(row, "get", lambda *_: "")("decision_outcome", ""), ""),
        _safe_text(getattr(row, "get", lambda *_: "")("legal_topic", ""), ""),
    ]
    joined = " ".join(part for part in parts if part)
    return re.sub(r"\s+", " ", joined).strip()


def build_feature_row(
    query_terms: Sequence[str],
    query_law_sections: Sequence[str],
    candidate_row: Any,
    base_scores: Dict[str, float],
    graph_features: Dict[str, float],
) -> Dict[str, float]:
    """Build one feature row for reranker training or inference."""
    candidate_text = build_candidate_text(candidate_row)
    candidate_tokens = set(tokenize_text(candidate_text))
    query_token_set = {token.lower() for token in query_terms if token}
    overlap_count = float(len(query_token_set.intersection(candidate_tokens)))
    overlap_ratio = overlap_count / max(float(len(query_token_set)), 1.0)

    topic_text = _safe_text(getattr(candidate_row, "get", lambda *_: "")("legal_topic", ""), "")
    topic_tokens = set(tokenize_text(topic_text))
    candidate_laws = parse_law_sections(getattr(candidate_row, "get", lambda *_: "")("law_sections", []))
    citation_count = max(_safe_float(getattr(candidate_row, "get", lambda *_: 0)("citation_count", 0), 0.0), 0.0)
    text_length = max(_safe_float(getattr(candidate_row, "get", lambda *_: 0)("text_length", 0), 0.0), 0.0)

    return {
        "hybrid_similarity": float(base_scores.get("hybrid_similarity", 0.0)),
        "cosine_similarity": float(base_scores.get("cosine_similarity", 0.0)),
        "bm25_score": float(base_scores.get("bm25_score", 0.0)),
        "law_overlap": float(base_scores.get("law_overlap", 0.0)),
        "topic_bonus": float(base_scores.get("topic_bonus", 0.0)),
        "connection_bonus": float(base_scores.get("connection_bonus", 0.0)),
        "citation_bonus": float(base_scores.get("citation_bonus", 0.0)),
        "authority_score": float(graph_features.get("authority_score", 0.0)),
        "pagerank": float(graph_features.get("pagerank", 0.0)),
        "in_degree": float(graph_features.get("in_degree", 0.0)),
        "citation_count_log": math.log1p(citation_count),
        "text_length_log": math.log1p(text_length),
        "term_overlap_ratio": overlap_ratio,
        "term_overlap_count": overlap_count,
        "topic_overlap": 1.0 if query_token_set.intersection(topic_tokens) else 0.0,
        "candidate_law_count": float(len(candidate_laws)),
    }


class LegalRelevanceReranker:
    """Binary classifier used as a learned relevance reranker."""

    def __init__(
        self,
        model: Optional[HistGradientBoostingClassifier] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.model = model or HistGradientBoostingClassifier(
            learning_rate=0.05,
            max_depth=6,
            max_iter=250,
            random_state=42,
        )
        self.feature_columns = list(FEATURE_COLUMNS)
        self.metadata = metadata or {}

    def _rows_to_matrix(self, feature_rows: Iterable[Dict[str, float]]) -> np.ndarray:
        rows = []
        for row in feature_rows:
            rows.append([float(row.get(column, 0.0)) for column in self.feature_columns])
        return np.asarray(rows, dtype=float)

    def fit(self, feature_rows: Sequence[Dict[str, float]], labels: Sequence[int]) -> "LegalRelevanceReranker":
        """Train the reranker on labeled feature rows."""
        X = self._rows_to_matrix(feature_rows)
        y = np.asarray(labels, dtype=int)
        self.model.fit(X, y)
        return self

    def predict_scores(self, feature_rows: Sequence[Dict[str, float]]) -> np.ndarray:
        """Predict relevance probabilities in the range [0, 1]."""
        if not feature_rows:
            return np.asarray([], dtype=float)

        X = self._rows_to_matrix(feature_rows)
        if hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba(X)
            return np.asarray(probs[:, 1], dtype=float)

        decision = self.model.decision_function(X)
        decision = np.asarray(decision, dtype=float)
        return 1.0 / (1.0 + np.exp(-decision))

    def save(self, path: Path) -> None:
        """Persist the trained reranker to disk."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {
                "model": self.model,
                "feature_columns": self.feature_columns,
                "metadata": self.metadata,
            },
            path,
        )

    @classmethod
    def load(cls, path: Path) -> "LegalRelevanceReranker":
        """Load a trained reranker from disk."""
        payload = joblib.load(Path(path))
        instance = cls(model=payload["model"], metadata=payload.get("metadata", {}))
        instance.feature_columns = list(payload.get("feature_columns", FEATURE_COLUMNS))
        return instance
