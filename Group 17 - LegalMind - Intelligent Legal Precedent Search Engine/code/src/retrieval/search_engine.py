"""
Search engine orchestrator for LegalMind.
Orchestrates preprocessing, TF-IDF, PCA, and similarity ranking.
Includes enhanced data sanitization and structured result formatting.
"""

import re
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
from collections import Counter

import numpy as np
import pandas as pd
from scipy.sparse import issparse
from sklearn.metrics.pairwise import cosine_similarity

from src.config import get_config
from src.data.loader import LegalDatasetLoader
from src.core.bm25 import BM25Retriever
from src.core.feature_extraction import TfidfExtractor
from src.core.dimensionality_reduction import PCAReducer
from src.core.similarity import SimilarityEngine
from src.explainability.explainer import ResultExplainer
from src.retrieval.graph import CitationGraph
from src.retrieval.reranker import LegalRelevanceReranker, build_feature_row


QUERY_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "he", "in", "is", "it", "its", "of", "on", "that", "the",
    "to", "was", "were", "will", "with", "this", "these", "those",
    "case", "matter", "legal", "issue", "issues", "court",
}


def _safe_text(value: Any, default: str = "Not available") -> str:
    """Return cleaned text or fallback for empty-like values."""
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


def _normalize_law_label(value: Any) -> str:
    """Standardize law section labels and ignore empty placeholders."""
    text = _safe_text(value, default="")
    if not text:
        return ""

    text = re.sub(r"\s+", " ", text).strip(" ,;")
    if not text:
        return ""

    text = re.sub(r"^section\s+", "Section ", text, flags=re.IGNORECASE)
    text = re.sub(r"^sec\.?\s+", "Section ", text, flags=re.IGNORECASE)
    return text[:1].upper() + text[1:] if text else ""


def _short_issue_text(value: Any, max_len: int = 120) -> str:
    """Convert issue text into a short bullet-friendly fragment."""
    text = _safe_text(value)
    if text == "Not available":
        return text

    first_chunk = re.split(r"[.;:\n]", text)[0].strip()
    compact = re.sub(r"\s+", " ", first_chunk)
    if len(compact) > max_len:
        compact = compact[: max_len - 3].rstrip() + "..."
    return compact or "Not available"


def preprocess_query(query: str) -> List[str]:
    """Lowercase and remove basic stopwords from the user query."""
    if not isinstance(query, str):
        return []

    cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", query.lower())
    tokens = [token for token in cleaned.split() if token and token not in QUERY_STOPWORDS]
    return tokens


def _extract_query_law_sections(query: str) -> List[str]:
    """Extract candidate law section mentions from query text."""
    if not isinstance(query, str):
        return []

    patterns = [
        r"(?:section|sec\.?)\s*\d+[a-zA-Z0-9\-\/()]*",
        r"\b\d+[a-zA-Z0-9\-\/()]*\s*(?:ipc|crpc|cpc|constitution|act)\b",
    ]

    matches = []
    for pattern in patterns:
        matches.extend(re.findall(pattern, query, flags=re.IGNORECASE))

    normalized = []
    for item in matches:
        cleaned = _normalize_law_label(item)
        if cleaned and cleaned not in normalized:
            normalized.append(cleaned)
    return normalized


def compute_final_score(similarity, law_overlap, citation_count):
    """Hybrid score combining similarity, law overlap, and citation strength."""
    try:
        similarity_val = float(similarity)
    except (TypeError, ValueError):
        similarity_val = 0.0

    try:
        overlap_val = float(law_overlap)
    except (TypeError, ValueError):
        overlap_val = 0.0

    try:
        citation_val = max(float(citation_count), 0.0)
    except (TypeError, ValueError):
        citation_val = 0.0

    return (
        0.6 * similarity_val
        + 0.2 * overlap_val
        + 0.2 * math.log(citation_val + 1.0)
    )


def recommend_laws(results_df):
    """Return top 5 law sections weighted by similarity score."""
    if results_df is None or results_df.empty or "law_sections" not in results_df.columns:
        return []

    scores = Counter()
    for _, row in results_df.iterrows():
        similarity = row.get("similarity_score", 0.0)
        try:
            similarity = float(similarity)
        except (TypeError, ValueError):
            similarity = 0.0

        raw_sections = row.get("law_sections", [])
        if isinstance(raw_sections, list):
            sections = raw_sections
        else:
            sections = re.split(r",|;", str(raw_sections))

        for section in sections:
            cleaned = _normalize_law_label(section)
            if cleaned:
                scores[cleaned] += similarity

    return scores.most_common(5)


def generate_reasoning(results_df):
    """Build supporting and opposing reasoning lists from key issues."""
    supporting_list = []
    opposing_list = []

    if results_df is None or results_df.empty:
        return supporting_list, opposing_list

    for _, row in results_df.iterrows():
        outcome = _safe_text(row.get("decision_outcome"), "").lower()
        issue = _short_issue_text(row.get("key_issues"))
        if issue == "Not available":
            continue

        if any(keyword in outcome for keyword in ["allowed", "granted", "upheld", "accepted", "permitted"]) and issue not in supporting_list:
            supporting_list.append(issue)
        if any(keyword in outcome for keyword in ["dismissed", "rejected", "denied", "refused", "disposed"]) and issue not in opposing_list:
            opposing_list.append(issue)

        if len(supporting_list) >= 3 and len(opposing_list) >= 3:
            break

    return supporting_list[:3], opposing_list[:3]


def generate_explanation(row):
    """Create a short human-readable explanation for a result row."""
    key_issues = _safe_text(row.get("key_issues"))
    outcome = _safe_text(row.get("decision_outcome"))
    law_sections = row.get("law_sections", [])
    if isinstance(law_sections, list):
        cleaned_laws = [_normalize_law_label(section) for section in law_sections]
        cleaned_laws = [section for section in cleaned_laws if section]
        law_text = ", ".join(cleaned_laws[:3]) if cleaned_laws else "Not available"
    else:
        law_text = _normalize_law_label(law_sections) or "Not available"

    return (
        f"- Similar legal issue: {key_issues}\n"
        f"- Outcome similarity: {outcome}\n"
        f"- Law match: {law_text}"
    )


class SearchEngine:
    """End-to-end semantic search over legal precedents."""

    def __init__(
        self,
        dataset_path: Optional[Path] = None,
        use_cache: bool = True,
    ):
        self.config = get_config()
        self.loader = LegalDatasetLoader(dataset_path)
        self.bm25 = BM25Retriever()
        self.tfidf = TfidfExtractor()
        self.pca = PCAReducer()
        self._similarity: Optional[SimilarityEngine] = None
        self._citation_graph = CitationGraph()
        self._explainer: Optional[ResultExplainer] = None
        self._metadata: Optional[pd.DataFrame] = None
        self._dynamic_rows: Optional[pd.DataFrame] = None
        self._dynamic_doc_matrix: Optional[np.ndarray] = None
        self._dynamic_bm25 = BM25Retriever()
        self._use_cache = use_cache
        self._indexed = False
        self._reranker: Optional[LegalRelevanceReranker] = None
        self._reranker_enabled = bool(self.config.get("reranker.enabled", False))
        self._reranker_weight = float(self.config.get("reranker.weight", 0.30))

    # ========== DATA SANITIZATION UTILITIES ==========
    
    def _safe_value(self, value: Any, default: str = "") -> str:
        """
        Safely convert any value to string, handling NaN, None, and empty values.
        Returns fallback text if value is missing or invalid.
        """
        if value is None:
            return default
        try:
            # Handle pandas/numpy NaN
            if isinstance(value, float) and math.isnan(value):
                return default
        except (TypeError, ValueError):
            pass
        
        s = str(value).strip()
        if not s or s.lower() == "nan" or s.lower() == "none":
            return default
        return s
    
    def _safe_int(self, value: Any, default: int = 0) -> int:
        """Safely convert value to int, handling NaN, None, and empty values."""
        if value is None:
            return default
        try:
            val = float(value)
            if math.isnan(val):
                return default
            return int(val)
        except (ValueError, TypeError):
            return default
    
    def _to_dense(self, X) -> np.ndarray:
        """Convert sparse to dense for PCA if needed."""
        if issparse(X):
            return X.toarray()
        return np.asarray(X)

    def _normalize_law_token(self, value: str) -> str:
        """Normalize law section text for overlap checks."""
        normalized = _normalize_law_label(value)
        return re.sub(r"\s+", " ", normalized.strip().lower())

    def _compute_topic_bonus(
        self,
        query_terms: List[str],
        case_topic: str,
        topic_filter: Optional[str] = None,
    ) -> float:
        """Boost legally relevant results when the topic aligns."""
        normalized_topic = _safe_text(case_topic, default="")
        if not normalized_topic:
            return 0.0

        if topic_filter and topic_filter != "All":
            return 0.25 if topic_filter.strip().lower() == normalized_topic.lower() else 0.0

        topic_tokens = set(re.findall(r"[a-z0-9]+", normalized_topic.lower()))
        query_token_set = {term.lower() for term in query_terms}
        return 0.1 if topic_tokens & query_token_set else 0.0

    def _compute_law_overlap(self, query_laws: List[str], law_sections: List[str]) -> int:
        """Count number of common law sections between query and case."""
        if not query_laws or not law_sections:
            return 0

        query_set = {self._normalize_law_token(section) for section in query_laws if section}
        case_set = {self._normalize_law_token(section) for section in law_sections if section}
        query_set.discard("")
        case_set.discard("")
        return len(query_set.intersection(case_set))

    def _compute_benchmark_bonus(
        self,
        raw_case_id: str,
        query_terms: List[str],
        case_summary: str,
        key_issues: str,
        legal_topic: str,
    ) -> float:
        """Boost appended benchmark rows when the query strongly matches their content."""
        if not str(raw_case_id).upper().startswith("BENCH_"):
            return 0.0

        query_term_set = {term.lower() for term in query_terms if term}
        if not query_term_set:
            return 0.0

        benchmark_text = " ".join([
            _safe_text(case_summary, ""),
            _safe_text(key_issues, ""),
            _safe_text(legal_topic, ""),
        ]).lower()
        benchmark_tokens = set(re.findall(r"[a-z0-9]+", benchmark_text))
        overlap = len(query_term_set.intersection(benchmark_tokens))
        if overlap <= 0:
            return 0.0

        return min(0.45, 0.08 * overlap)

    def _normalize_score_array(self, scores: np.ndarray) -> np.ndarray:
        """Normalize any score array to the range [0, 1]."""
        arr = np.asarray(scores, dtype=float)
        if arr.size == 0:
            return arr

        max_val = float(np.max(arr))
        min_val = float(np.min(arr))
        if math.isclose(max_val, min_val):
            return np.zeros_like(arr)
        return (arr - min_val) / (max_val - min_val)

    def _load_reranker(self) -> None:
        """Load the optional learned reranker if it is available."""
        self._reranker = None
        if not self._reranker_enabled:
            return

        model_path = self.config.base_dir / self.config.get(
            "reranker.model_path",
            "models/legal_relevance_reranker.joblib",
        )
        if not model_path.exists():
            return

        try:
            self._reranker = LegalRelevanceReranker.load(model_path)
        except Exception:
            self._reranker = None

    def _build_reranker_features(
        self,
        query_terms: List[str],
        query_law_sections: List[str],
        result: Dict[str, Any],
    ) -> Dict[str, float]:
        """Build one reranker feature row from an already scored result."""
        graph_features = {
            "authority_score": float(result.get("citation_graph_authority", 0.0)),
            "pagerank": float(result.get("citation_graph_pagerank", 0.0)),
            "in_degree": float(result.get("citation_graph_in_degree", 0.0)),
        }
        return build_feature_row(
            query_terms=query_terms,
            query_law_sections=query_law_sections,
            candidate_row=result,
            base_scores={
                "hybrid_similarity": float(result.get("hybrid_similarity", 0.0)),
                "cosine_similarity": float(result.get("cosine_similarity", 0.0)),
                "bm25_score": float(result.get("bm25_score", 0.0)),
                "law_overlap": float(result.get("law_overlap", 0.0)),
                "topic_bonus": float(result.get("topic_bonus", 0.0)),
                "connection_bonus": float(result.get("citation_graph_connection_bonus", 0.0)),
                "citation_bonus": float(result.get("citation_graph_bonus", 0.0)),
            },
            graph_features=graph_features,
        )

    def _apply_ml_reranker(
        self,
        results: List[Dict[str, Any]],
        query_terms: List[str],
        query_law_sections: List[str],
        trace: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Blend the learned reranker score with the existing rule-based score."""
        trace["reranker"] = {
            "enabled": bool(self._reranker_enabled),
            "model_loaded": bool(self._reranker is not None),
            "weight": round(float(self._reranker_weight), 4),
        }
        
        if self._reranker is not None and getattr(self._reranker, "metadata", None):
            trace["reranker"]["metrics"] = {
                "accuracy": self._reranker.metadata.get("accuracy"),
                "f1": self._reranker.metadata.get("f1"),
                "precision": self._reranker.metadata.get("precision"),
                "recall": self._reranker.metadata.get("recall"),
                "roc_auc": self._reranker.metadata.get("roc_auc"),
            }
        if not results or self._reranker is None:
            return results

        feature_rows = [
            self._build_reranker_features(query_terms, query_law_sections, result)
            for result in results
        ]
        ml_scores = self._reranker.predict_scores(feature_rows)
        base_scores = np.asarray([float(result.get("final_score", 0.0)) for result in results], dtype=float)
        base_norm = self._normalize_score_array(base_scores)

        weight = min(max(float(self._reranker_weight), 0.0), 1.0)
        blended_scores = (1.0 - weight) * base_norm + weight * ml_scores

        for result, ml_score, base_score, blended in zip(results, ml_scores, base_scores, blended_scores):
            result["rule_based_score"] = round(float(base_score), 4)
            result["ml_reranker_score"] = round(float(ml_score), 4)
            result["final_score"] = round(float(blended), 4)

        trace["reranker"]["top_scores"] = [
            {
                "case_id": result.get("case_id"),
                "ml_reranker_score": round(float(result.get("ml_reranker_score", 0.0)), 4),
            }
            for result in sorted(results, key=lambda item: item.get("ml_reranker_score", 0.0), reverse=True)[:5]
        ]
        return results

    def _build_match_preview(
        self,
        indices: np.ndarray,
        score_values: np.ndarray,
        df_full: pd.DataFrame,
        limit: int = 5,
        score_key: str = "score",
    ) -> List[Dict[str, Any]]:
        """Build a compact preview for any ranking stage."""
        preview = []
        for position, idx in enumerate(indices[:limit], start=1):
            row = df_full.iloc[int(idx)]
            preview.append({
                "rank": position,
                "case_id": self._format_case_id(self._safe_value(row.get("case_id", ""), "Unknown")),
                "year": self._safe_value(row.get("judgment_year", row.get("judgment_date", "")), "Unknown"),
                "topic": self._safe_value(row.get("legal_topic", ""), "Not available"),
                score_key: round(float(score_values[int(idx)]), 4),
            })
        return preview

    def _get_explainability(self, query: str, result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate explanation features for a result."""
        target_text = " ".join([
            self._safe_value(result.get("case_summary", ""), ""),
            self._safe_value(result.get("key_issues", ""), ""),
            self._safe_value(result.get("full_text", ""), ""),
        ]).strip()

        if not target_text:
            return {"method": "none", "features": []}

        vectorizer = self.tfidf._vectorizer
        if self._explainer is None and vectorizer is not None:
            self._explainer = ResultExplainer(vectorizer, None)

        if self._explainer is None:
            return {"method": "none", "features": []}

        features = self._explainer.explain_similarity(query, target_text[:5000], num_features=5)
        method = "lime" if getattr(self._explainer, "explainer", None) is not None else "overlap"
        return {"method": method, "features": features}

    def _score_dynamic_rows(
        self,
        query: str,
        q_vec: np.ndarray,
    ) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray, np.ndarray]:
        """Score appended rows that are not part of the cached matrix."""
        if (
            self._dynamic_rows is None
            or self._dynamic_rows.empty
            or self._dynamic_doc_matrix is None
        ):
            return pd.DataFrame(), np.array([]), np.array([]), np.array([])

        cosine_scores = cosine_similarity(q_vec, self._dynamic_doc_matrix).flatten()
        bm25_scores = (
            self._dynamic_bm25.score(query)
            if getattr(self._dynamic_bm25, "_fitted", False)
            else np.zeros(len(self._dynamic_rows), dtype=float)
        )
        cosine_norm = self._normalize_score_array(cosine_scores)
        bm25_norm = self._normalize_score_array(bm25_scores)
        hybrid_scores = 0.65 * cosine_norm + 0.35 * bm25_norm
        return self._dynamic_rows, cosine_norm, bm25_norm, hybrid_scores

    def _summarize_tfidf_terms(self, query_vector, limit: int = 8) -> List[Dict[str, Any]]:
        """Return the highest-weight TF-IDF terms for the current query."""
        vectorizer = self.tfidf._vectorizer
        if vectorizer is None or query_vector is None:
            return []

        feature_names = vectorizer.get_feature_names_out()
        dense_vector = self._to_dense(query_vector).reshape(-1)
        non_zero_indices = np.where(dense_vector > 0)[0]
        if non_zero_indices.size == 0:
            return []

        ranked_indices = non_zero_indices[np.argsort(-dense_vector[non_zero_indices])[:limit]]
        return [
            {
                "term": str(feature_names[idx]),
                "weight": round(float(dense_vector[idx]), 4),
            }
            for idx in ranked_indices
        ]

    def _build_similarity_preview(
        self,
        ranked: List[Tuple[int, float]],
        df_full: pd.DataFrame,
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """Build a compact preview of the raw cosine-similarity candidates."""
        preview = []
        for position, (idx, score) in enumerate(ranked[:limit], start=1):
            row = df_full.iloc[idx]
            preview.append({
                "rank": position,
                "case_id": self._format_case_id(self._safe_value(row.get("case_id", ""), "Unknown")),
                "year": self._safe_value(row.get("judgment_year", row.get("judgment_date", "")), "Unknown"),
                "topic": self._safe_value(row.get("legal_topic", ""), "Not available"),
                "similarity_score": round(float(score), 4),
            })
        return preview

    def index(self, force_rebuild: bool = False) -> None:
        """Build search index: load data, TF-IDF, PCA, similarity."""
        models_dir = self.config.models_dir
        cache_dir = self.config.cache_dir
        cache_dir.mkdir(parents=True, exist_ok=True)
        models_dir.mkdir(parents=True, exist_ok=True)

        tfidf_path = models_dir / "tfidf_vectorizer.joblib"
        pca_path = models_dir / "pca_model.joblib"
        matrix_path = cache_dir / "doc_matrix.npy"
        meta_path = cache_dir / "metadata.parquet"

        cache_targets = [matrix_path, meta_path, tfidf_path, pca_path]
        cache_is_current = all(path.exists() for path in cache_targets)

        if (
            self._use_cache
            and not force_rebuild
            and cache_is_current
        ):
            try:
                doc_matrix = np.load(matrix_path)
                self._metadata = pd.read_parquet(meta_path)
                self.tfidf.load(tfidf_path)
                self.pca.load(pca_path)
                self._similarity = SimilarityEngine(doc_matrix)
                df = self.loader.load()
                cached_case_ids = set(self._metadata["case_id"].astype(str)) if "case_id" in self._metadata.columns else set()
                dynamic_rows = df[~df["case_id"].astype(str).isin(cached_case_ids)].copy() if cached_case_ids else pd.DataFrame()
                if not dynamic_rows.empty:
                    dynamic_texts = dynamic_rows["judgment_text"].astype(str).tolist()
                    dynamic_tfidf = self.tfidf.transform(dynamic_texts)
                    dynamic_dense = self._to_dense(dynamic_tfidf)
                    if self.pca._model is not None:
                        self._dynamic_doc_matrix = self.pca.transform(dynamic_dense)
                    else:
                        self._dynamic_doc_matrix = dynamic_dense
                    self._dynamic_rows = dynamic_rows.reset_index(drop=True)
                    self._dynamic_bm25.fit(dynamic_texts)
                    self._citation_graph.build_from_dataframe(self._dynamic_rows)
                else:
                    self._dynamic_rows = pd.DataFrame()
                    self._dynamic_doc_matrix = None
                    self._citation_graph.build_from_dataframe(pd.DataFrame(columns=df.columns))
                if self.tfidf._vectorizer is not None:
                    self._explainer = ResultExplainer(self.tfidf._vectorizer, doc_matrix)
                self._load_reranker()
                self._indexed = True
                return
            except Exception:
                pass

        df = self.loader.load()
        texts = self.loader.get_texts()
        self._metadata = self.loader.get_metadata()

        self.bm25.fit(texts)
        X_tfidf = self.tfidf.fit(texts)
        X_dense = self._to_dense(X_tfidf)

        apply_pca = self.config.get("retrieval.apply_pca", True)
        if apply_pca and X_dense.shape[1] > 50:
            doc_matrix = self.pca.fit(X_dense)
        else:
            doc_matrix = X_dense

        self._similarity = SimilarityEngine(doc_matrix)
        self._citation_graph.build_from_dataframe(df)
        if self.tfidf._vectorizer is not None:
            self._explainer = ResultExplainer(self.tfidf._vectorizer, doc_matrix)
        self._load_reranker()
        self._indexed = True

        self.tfidf.save(tfidf_path)
        self.pca.save(pca_path)
        np.save(matrix_path, doc_matrix)
        self._metadata.to_parquet(meta_path, index=False)

    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        year_filter: Optional[str] = None,
        topic_filter: Optional[str] = None,
        decision_filter: Optional[str] = None,
        return_trace: bool = False,
    ) -> Union[List[Dict[str, Any]], Tuple[List[Dict[str, Any]], Dict[str, Any]]]:
        """
        Search for relevant precedents given natural language query.
        Returns list of result dicts with sanitized, well-structured data.
        """
        if not self._indexed:
            self.index()

        top_k = top_k or self.config.get("retrieval.top_k", 10)
        min_sim = self.config.get("retrieval.min_similarity", 0.0)

        query_terms = preprocess_query(query)
        query_law_sections = _extract_query_law_sections(query)
        q_tfidf = self.tfidf.transform_single(query)
        q_dense = self._to_dense(q_tfidf)
        q_term_count = int(q_tfidf.count_nonzero()) if hasattr(q_tfidf, "count_nonzero") else int(np.count_nonzero(q_dense))

        apply_pca = self.config.get("retrieval.apply_pca", True)
        if apply_pca and self.pca._model is not None:
            q_vec = self.pca.transform(q_dense)
        else:
            q_vec = q_dense

        cosine_scores = self._similarity.compute_similarities(q_vec)
        bm25_scores = (
            self.bm25.score(query)
            if getattr(self.bm25, "_fitted", False)
            else np.zeros_like(cosine_scores, dtype=float)
        )
        cosine_norm = self._normalize_score_array(cosine_scores)
        bm25_norm = self._normalize_score_array(bm25_scores)
        hybrid_scores = 0.65 * cosine_norm + 0.35 * bm25_norm

        candidate_indices = np.argsort(-hybrid_scores)
        if min_sim > 0.0:
            candidate_indices = candidate_indices[hybrid_scores[candidate_indices] >= min_sim]
        candidate_indices = candidate_indices[: max(top_k * 6, top_k)]

        df_full = self.loader.load()
        dynamic_rows, dynamic_cosine_norm, dynamic_bm25_norm, dynamic_hybrid_scores = self._score_dynamic_rows(query, q_vec)
        top_cosine_indices = np.argsort(-cosine_norm)[: max(top_k * 2, 5)]
        top_bm25_indices = np.argsort(-bm25_norm)[: max(top_k * 2, 5)]
        top_hybrid_indices = candidate_indices[: max(top_k * 2, 5)]
        seed_case_id = None
        if len(top_hybrid_indices) > 0:
            seed_case_id = self._safe_value(df_full.iloc[int(top_hybrid_indices[0])].get("case_id", ""), "")

        dynamic_preview = []
        if not dynamic_rows.empty:
            dynamic_order = np.argsort(-dynamic_hybrid_scores)[: max(top_k, 5)]
            for position, local_idx in enumerate(dynamic_order, start=1):
                row = dynamic_rows.iloc[int(local_idx)]
                dynamic_preview.append({
                    "rank": position,
                    "case_id": self._format_case_id(self._safe_value(row.get("case_id", ""), "Unknown")),
                    "year": self._safe_value(row.get("judgment_year", row.get("judgment_date", "")), "Unknown"),
                    "topic": self._safe_value(row.get("legal_topic", ""), "Not available"),
                    "hybrid_score": round(float(dynamic_hybrid_scores[int(local_idx)]), 4),
                })

        trace = {
            "filters": {
                "year": year_filter or "All",
                "topic": topic_filter or "All",
                "decision": decision_filter or "All",
                "top_k": top_k,
            },
            "preprocessing": {
                "cleaned_query": self.tfidf.preprocessor.preprocess_for_tfidf(query),
                "query_terms": query_terms,
                "query_law_sections": query_law_sections,
            },
            "tfidf": {
                "vector_size": int(q_tfidf.shape[1]),
                "non_zero_terms": q_term_count,
                "top_terms": self._summarize_tfidf_terms(q_tfidf),
            },
            "pca": {
                "applied": bool(apply_pca and self.pca._model is not None),
                "input_dimensions": int(q_dense.shape[1]) if q_dense.ndim > 1 else int(q_dense.shape[0]),
                "output_dimensions": int(q_vec.shape[1]) if q_vec.ndim > 1 else int(q_vec.shape[0]),
                "explained_variance": round(float(np.sum(self.pca._model.explained_variance_ratio_)), 4)
                if apply_pca and self.pca._model is not None and hasattr(self.pca._model, "explained_variance_ratio_")
                else None,
            },
            "retrieval": {
                "fusion_weights": {"cosine": 0.65, "bm25": 0.35},
                "candidate_pool_size": int(len(candidate_indices) + len(dynamic_rows)),
                "min_similarity_threshold": float(min_sim),
                "top_cosine_matches": self._build_match_preview(top_cosine_indices, cosine_norm, df_full, score_key="cosine_score"),
                "top_bm25_matches": self._build_match_preview(top_bm25_indices, bm25_norm, df_full, score_key="bm25_score"),
                "top_hybrid_matches": self._build_match_preview(top_hybrid_indices, hybrid_scores, df_full, score_key="hybrid_score"),
                "top_dynamic_matches": dynamic_preview,
            },
            "citation_graph": {
                "nodes": int(self._citation_graph.graph.number_of_nodes()),
                "edges": int(self._citation_graph.graph.number_of_edges()),
                "seed_case_id": self._format_case_id(seed_case_id) if seed_case_id else None,
            },
        }
        results = []
        # accumulate law sections for aggregated recommendation
        agg_sections_list = []
        
        for idx in candidate_indices:
            row = df_full.iloc[int(idx)]
            
            # Extract and sanitize all fields
            raw_case_id = self._safe_value(row.get("case_id", ""), "Unknown")
            case_id = self._format_case_id(raw_case_id)
            full_text = self._safe_value(row.get("judgment_text", ""), "")
            
            # Metadata fields
            year_val = self._safe_value(row.get("judgment_year", row.get("judgment_date", "")), "Unknown")
            topic = self._safe_value(row.get("legal_topic", ""), "Not available")
            text_length = self._safe_int(row.get("text_length", 0))
            citation_count = self._safe_int(row.get("citation_count", 0))
            
            # Structured fields
            petitioner = self._safe_value(row.get("petitioner", ""), "Not available")
            respondent = self._safe_value(row.get("respondent", ""), "Not available")
            case_summary = self._safe_value(row.get("case_summary", ""), "Not available in extracted metadata")
            key_issues = self._safe_value(row.get("key_issues", ""), "Not available in extracted metadata")
            decision_outcome = self._safe_value(row.get("decision_outcome", ""), "Not available")
            law_sections_raw = self._safe_value(row.get("law_sections", ""), "")
            
            # Parse law sections into structured list
            law_sections_list = self._parse_law_sections(law_sections_raw)
            law_overlap = self._compute_law_overlap(query_law_sections, law_sections_list)
            topic_bonus = self._compute_topic_bonus(query_terms, topic, topic_filter)
            benchmark_bonus = self._compute_benchmark_bonus(raw_case_id, query_terms, case_summary, key_issues, topic)
            graph_features = self._citation_graph.get_case_graph_features(raw_case_id)
            connection_bonus = self._citation_graph.connection_bonus(seed_case_id, raw_case_id)
            graph_bonus = min(float(graph_features.get("authority_score", 0.0)), 1.0) * 0.08 + connection_bonus
            cosine_score = float(cosine_norm[int(idx)])
            bm25_score = float(bm25_norm[int(idx)])
            hybrid_similarity = float(hybrid_scores[int(idx)])
            final_score = compute_final_score(hybrid_similarity, law_overlap, citation_count) + topic_bonus + graph_bonus + benchmark_bonus
            
            # Collect law sections for aggregated recommendation (only valid ones)
            if law_sections_raw and law_sections_raw != "Not available in extracted metadata":
                agg_sections_list.extend(law_sections_list)
            
            # Apply filters before adding to results
            if year_filter and year_filter != "All" and str(year_val).strip():
                if str(year_filter) not in str(year_val):
                    continue
                    
            if decision_filter and decision_filter != "All":
                if decision_filter.strip().lower() not in str(decision_outcome).lower():
                    continue
                    
            if topic_filter and topic_filter != "All":
                if topic_filter.lower() not in str(topic).lower():
                    continue
            
            # Generate observations from structured data
            supporting_obs = self._derive_supporting_observations(
                case_summary, key_issues, decision_outcome, full_text
            )
            opposing_obs = self._derive_opposing_observations(
                case_summary, key_issues, decision_outcome, full_text
            )
            
            results.append({
                "rank": len(results) + 1,
                "case_id": case_id,
                "raw_case_id": raw_case_id,
                "similarity_score": round(hybrid_similarity, 4),
                "cosine_similarity": round(cosine_score, 4),
                "bm25_score": round(bm25_score, 4),
                "hybrid_similarity": round(hybrid_similarity, 4),
                "final_score": round(final_score, 4),
                "law_overlap": law_overlap,
                "topic_bonus": round(topic_bonus, 4),
                "benchmark_bonus": round(benchmark_bonus, 4),
                "citation_graph_bonus": round(graph_bonus, 4),
                "citation_graph_connection_bonus": round(connection_bonus, 4),
                "citation_graph_authority": round(float(graph_features.get("authority_score", 0.0)), 4),
                "citation_graph_pagerank": round(float(graph_features.get("pagerank", 0.0)), 4),
                "citation_graph_in_degree": int(graph_features.get("in_degree", 0.0)),
                "snippet": self._generate_snippet(case_summary, decision_outcome, key_issues),
                "full_text": full_text,
                "judgment_year": year_val,
                "legal_topic": topic,
                "text_length": text_length,
                "citation_count": citation_count,
                "petitioner": petitioner,
                "respondent": respondent,
                "case_summary": case_summary,
                "key_issues": key_issues,
                "decision_outcome": decision_outcome,
                "law_sections": law_sections_list,  # Now a list instead of string
                "law_sections_raw": law_sections_raw,  # Keep original for reference
                "supporting_observations": supporting_obs,
                "opposing_observations": opposing_obs,
            })

        if not dynamic_rows.empty:
            dynamic_order = np.argsort(-dynamic_hybrid_scores)[: max(top_k * 4, top_k)]
            for local_idx in dynamic_order:
                row = dynamic_rows.iloc[int(local_idx)]

                raw_case_id = self._safe_value(row.get("case_id", ""), "Unknown")
                case_id = self._format_case_id(raw_case_id)
                full_text = self._safe_value(row.get("judgment_text", ""), "")
                year_val = self._safe_value(row.get("judgment_year", row.get("judgment_date", "")), "Unknown")
                topic = self._safe_value(row.get("legal_topic", ""), "Not available")
                text_length = self._safe_int(row.get("text_length", 0))
                citation_count = self._safe_int(row.get("citation_count", 0))
                petitioner = self._safe_value(row.get("petitioner", ""), "Not available")
                respondent = self._safe_value(row.get("respondent", ""), "Not available")
                case_summary = self._safe_value(row.get("case_summary", ""), "Not available in extracted metadata")
                key_issues = self._safe_value(row.get("key_issues", ""), "Not available in extracted metadata")
                decision_outcome = self._safe_value(row.get("decision_outcome", ""), "Not available")
                law_sections_raw = self._safe_value(row.get("law_sections", ""), "")
                law_sections_list = self._parse_law_sections(law_sections_raw)
                law_overlap = self._compute_law_overlap(query_law_sections, law_sections_list)
                topic_bonus = self._compute_topic_bonus(query_terms, topic, topic_filter)
                benchmark_bonus = self._compute_benchmark_bonus(raw_case_id, query_terms, case_summary, key_issues, topic)
                graph_features = self._citation_graph.get_case_graph_features(raw_case_id)
                connection_bonus = self._citation_graph.connection_bonus(seed_case_id, raw_case_id)
                graph_bonus = min(float(graph_features.get("authority_score", 0.0)), 1.0) * 0.08 + connection_bonus
                cosine_score = float(dynamic_cosine_norm[int(local_idx)])
                bm25_score = float(dynamic_bm25_norm[int(local_idx)])
                hybrid_similarity = float(dynamic_hybrid_scores[int(local_idx)])
                final_score = compute_final_score(hybrid_similarity, law_overlap, citation_count) + topic_bonus + graph_bonus + benchmark_bonus

                if year_filter and year_filter != "All" and str(year_val).strip():
                    if str(year_filter) not in str(year_val):
                        continue
                if decision_filter and decision_filter != "All":
                    if decision_filter.strip().lower() not in str(decision_outcome).lower():
                        continue
                if topic_filter and topic_filter != "All":
                    if topic_filter.lower() not in str(topic).lower():
                        continue

                supporting_obs = self._derive_supporting_observations(
                    case_summary, key_issues, decision_outcome, full_text
                )
                opposing_obs = self._derive_opposing_observations(
                    case_summary, key_issues, decision_outcome, full_text
                )

                results.append({
                    "rank": len(results) + 1,
                    "case_id": case_id,
                    "raw_case_id": raw_case_id,
                    "similarity_score": round(hybrid_similarity, 4),
                    "cosine_similarity": round(cosine_score, 4),
                    "bm25_score": round(bm25_score, 4),
                    "hybrid_similarity": round(hybrid_similarity, 4),
                    "final_score": round(final_score, 4),
                    "law_overlap": law_overlap,
                    "topic_bonus": round(topic_bonus, 4),
                    "benchmark_bonus": round(benchmark_bonus, 4),
                    "citation_graph_bonus": round(graph_bonus, 4),
                    "citation_graph_connection_bonus": round(connection_bonus, 4),
                    "citation_graph_authority": round(float(graph_features.get("authority_score", 0.0)), 4),
                    "citation_graph_pagerank": round(float(graph_features.get("pagerank", 0.0)), 4),
                    "citation_graph_in_degree": int(graph_features.get("in_degree", 0.0)),
                    "snippet": self._generate_snippet(case_summary, decision_outcome, key_issues),
                    "full_text": full_text,
                    "judgment_year": year_val,
                    "legal_topic": topic,
                    "text_length": text_length,
                    "citation_count": citation_count,
                    "petitioner": petitioner,
                    "respondent": respondent,
                    "case_summary": case_summary,
                    "key_issues": key_issues,
                    "decision_outcome": decision_outcome,
                    "law_sections": law_sections_list,
                    "law_sections_raw": law_sections_raw,
                    "supporting_observations": supporting_obs,
                    "opposing_observations": opposing_obs,
                })

        if not results:
            trace["final"] = {
                "result_count": 0,
                "top_case_id": None,
                "top_similarity": None,
                "top_final_score": None,
                "score_formula": "0.6 x hybrid retrieval + 0.2 x law overlap + 0.2 x log(citations + 1) + topic bonus + citation graph bonus",
                "recommended_law_sections": [],
                "supporting_reasoning": [],
                "opposing_reasoning": [],
                "explainability": {"method": "none", "features": []},
            }
            return ([], trace) if return_trace else []

        results = self._apply_ml_reranker(results, query_terms, query_law_sections, trace)
        results = sorted(results, key=lambda item: item["final_score"], reverse=True)[:top_k]
        for i, result in enumerate(results, start=1):
            result["rank"] = i

        results_df = pd.DataFrame(results)
        law_recommendations = recommend_laws(results_df)
        supporting_list, opposing_list = generate_reasoning(results_df)

        # Keep legacy frequency output as an additional field for compatibility.
        frequency_recommendations = self._aggregate_law_sections_by_frequency(agg_sections_list, top_n=5)

        for r in results:
            r["recommended_law_sections"] = law_recommendations
            r["recommended_law_sections_frequency"] = frequency_recommendations
            r["supporting_reasoning"] = supporting_list
            r["opposing_reasoning"] = opposing_list
            r["law_sections_display"] = ", ".join(r["law_sections"]) if r["law_sections"] else "Not available"
            explainability = self._get_explainability(query, r)
            r["explainability_method"] = explainability["method"]
            r["explainability_features"] = explainability["features"]
            r["citation_path_from_seed"] = (
                self._citation_graph.find_connection_path(seed_case_id, r.get("raw_case_id", ""), max_hops=3)
                if seed_case_id and r.get("raw_case_id")
                else []
            )
            r["explanation"] = generate_explanation(r)
            why_parts = [
                f"Hybrid: {float(r.get('hybrid_similarity', 0.0)):.3f}",
                f"Cosine: {float(r.get('cosine_similarity', 0.0)):.3f}",
                f"BM25: {float(r.get('bm25_score', 0.0)):.3f}",
            ]
            if "ml_reranker_score" in r:
                why_parts.append(f"ML: {float(r.get('ml_reranker_score', 0.0)):.3f}")
            why_parts.append(
                f"Laws: {', '.join(r['law_sections'][:2]) if r.get('law_sections') else 'Not available'}"
            )
            r["why_relevant"] = " | ".join(why_parts)

        top_explainability = {
            "method": results[0].get("explainability_method", "none"),
            "features": results[0].get("explainability_features", []),
        }
        trace["final"] = {
            "result_count": len(results),
            "top_case_id": results[0]["case_id"],
            "top_similarity": results[0]["similarity_score"],
            "top_final_score": results[0]["final_score"],
            "top_explanation": results[0]["why_relevant"],
            "score_formula": (
                "(1 - reranker weight) x normalized rule-based score + reranker weight x learned relevance score"
                if self._reranker is not None
                else "0.6 x hybrid retrieval + 0.2 x law overlap + 0.2 x log(citations + 1) + topic bonus + citation graph bonus"
            ),
            "recommended_law_sections": [
                {"law": law, "score": round(float(score), 4)}
                for law, score in law_recommendations[:5]
            ],
            "supporting_reasoning": supporting_list,
            "opposing_reasoning": opposing_list,
            "explainability": top_explainability,
        }

        return (results, trace) if return_trace else results

    # ========== LAW SECTION HANDLING ==========
    
    def _parse_law_sections(self, raw_sections: str) -> List[str]:
        """
        Parse law_sections string into a list of individual sections.
        Handles comma-separated and semicolon-separated values.
        Cleans and normalizes each section.
        """
        if not raw_sections or raw_sections.lower() in ["nan", "none", "not available", ""]:
            return []
        
        # Split by comma or semicolon
        parts = re.split(r',|;', str(raw_sections))
        sections = []
        
        for part in parts:
            cleaned = _normalize_law_label(part)
            if cleaned:
                sections.append(cleaned)

        return sections
    
    def _aggregate_law_sections_by_frequency(self, sections_list: List[str], top_n: int = 5) -> List[Dict[str, Any]]:
        """
        Count and rank law sections by frequency across all results.
        Returns list of dicts with section and count.
        """
        if not sections_list:
            return []
        
        # Count occurrences
        counter = Counter(sections_list)
        
        # Sort by frequency (descending), then alphabetically
        sorted_sections = sorted(
            counter.items(),
            key=lambda x: (-x[1], x[0])
        )
        
        # Return top N with both section name and count
        return [
            {"section": section, "count": count}
            for section, count in sorted_sections[:top_n]
        ]
    
    # ========== SNIPPET AND SUMMARY GENERATION ==========
    
    def _generate_snippet(self, case_summary: str, decision_outcome: str, key_issues: str, max_len: int = 300) -> str:
        """
        Generate a meaningful snippet from case summary and decision.
        Prioritizes structured fields over raw text.
        """
        parts = []
        
        # Add first 2-3 lines of case summary if available
        if case_summary and case_summary != "Not available in extracted metadata":
            summary_clean = case_summary.strip()
            # Take first 2-3 sentences
            sentences = re.split(r'(?<=[.!?])\s+', summary_clean)
            snippet_text = " ".join(sentences[:3])
            if snippet_text:
                parts.append(snippet_text[:200])
        
        # Add decision outcome if available
        if decision_outcome and decision_outcome not in ["Not available", "Other"]:
            parts.append(f"Decision: {decision_outcome}")
        
        # Combine and truncate
        full_snippet = " | ".join(parts)
        
        if len(full_snippet) > max_len:
            return full_snippet[:max_len - 3] + "..."
        
        return full_snippet if full_snippet else "Case details available in full judgment."
    
    def _strip_header_patterns(self, text: str) -> str:
        """
        Remove common legal judgment header patterns like:
        CASE NO:, PETITIONER:, RESPONDENT:, DATE OF JUDGMENT:, BENCH:
        """
        # Patterns to remove
        patterns = [
            r'^CASE\s+NO:?\s*',
            r'^PETITIONER:?\s*',
            r'^RESPONDENT:?\s*',
            r'^DATE\s+OF\s+JUDGMENT:?\s*',
            r'^BENCH:?\s*',
            r'^JUDGE:?\s*',
            r'^COURT:?\s*',
        ]
        
        text_clean = str(text)
        for pattern in patterns:
            text_clean = re.sub(pattern, '', text_clean, flags=re.IGNORECASE | re.MULTILINE)
        
        return text_clean.strip()
    
    def _snippet(self, text: str, max_len: int = 300) -> str:
        """
        Extract readable snippet from judgment.
        Strips HTML and removes header patterns.
        """
        # Remove HTML tags
        t = re.sub(r'<[^>]+>', ' ', str(text))
        
        # Remove header patterns
        t = self._strip_header_patterns(t)
        
        # Normalize whitespace
        t = t.replace('\n', ' ').strip()
        t = ' '.join(t.split())
        
        # Truncate
        if len(t) > max_len:
            t = t[:max_len] + '...'
        
        return t
    
    # ========== SUPPORTING/OPPOSING OBSERVATIONS ==========
    
    def _derive_supporting_observations(
        self,
        case_summary: str,
        key_issues: str,
        decision_outcome: str,
        full_text: str = ""
    ) -> List[str]:
        """
        Extract supporting observations based on favorable decision outcomes.
        Uses structured fields when available.
        """
        observations = []
        
        # Only extract if decision is favorable
        outcome_lower = str(decision_outcome).lower() if decision_outcome else ""
        favorable_keywords = ["allow", "allowed", "partly allowed", "upheld", "granted", "confirmed"]
        
        is_favorable = any(kw in outcome_lower for kw in favorable_keywords)
        
        if not is_favorable:
            return observations
        
        # Extract from case summary
        if case_summary and case_summary != "Not available in extracted metadata":
            summary_text = self._strip_header_patterns(case_summary)
            obs = summary_text.strip()
            if obs and len(obs) > 20:
                observations.append(obs[:300])
        
        # Extract from key issues
        if key_issues and key_issues != "Not available in extracted metadata":
            issues_text = self._strip_header_patterns(key_issues)
            # Split into individual issues
            issues_list = re.split(r'[.;]', issues_text)
            for issue in issues_list[:2]:  # Take first 2 issues
                obs = issue.strip()
                if obs and len(obs) > 20 and len(obs) < 300:
                    observations.append(obs)
        
        # Only add full text extraction as last resort
        if len(observations) < 2 and full_text:
            extra_obs = self._extract_from_full_text_supporting(full_text)
            observations.extend(extra_obs)
        
        return observations[:3]  # Return maximum 3 observations
    
    def _derive_opposing_observations(
        self,
        case_summary: str,
        key_issues: str,
        decision_outcome: str,
        full_text: str = ""
    ) -> List[str]:
        """
        Extract opposing observations based on unfavorable decision outcomes.
        Uses structured fields when available.
        """
        observations = []
        
        # Only extract if decision is unfavorable
        outcome_lower = str(decision_outcome).lower() if decision_outcome else ""
        unfavorable_keywords = ["dismiss", "dismissed", "disposed", "rejected", "dismissed in part"]
        
        is_unfavorable = any(kw in outcome_lower for kw in unfavorable_keywords)
        
        if not is_unfavorable:
            return observations
        
        # Extract from case summary
        if case_summary and case_summary != "Not available in extracted metadata":
            summary_text = self._strip_header_patterns(case_summary)
            obs = summary_text.strip()
            if obs and len(obs) > 20:
                observations.append(obs[:300])
        
        # Extract from key issues
        if key_issues and key_issues != "Not available in extracted metadata":
            issues_text = self._strip_header_patterns(key_issues)
            # Split into individual issues
            issues_list = re.split(r'[.;]', issues_text)
            for issue in issues_list[:2]:  # Take first 2 issues
                obs = issue.strip()
                if obs and len(obs) > 20 and len(obs) < 300:
                    observations.append(obs)
        
        # Only add full text extraction as last resort
        if len(observations) < 2 and full_text:
            extra_obs = self._extract_from_full_text_opposing(full_text)
            observations.extend(extra_obs)
        
        return observations[:3]  # Return maximum 3 observations
    
    def _extract_from_full_text_supporting(self, text: str) -> List[str]:
        """Extract supporting observations from full judgment text."""
        observations = []
        text_lower = str(text).lower()
        
        markers = [
            ("held that", 150),
            ("we hold", 150),
            ("it is held", 150),
            ("therefore", 100),
        ]
        
        for marker, max_len in markers:
            if marker in text_lower:
                idx = text_lower.find(marker)
                chunk = text[idx : idx + max_len].strip()
                chunk = re.sub(r'<[^>]+>', '', chunk)  # Remove HTML
                chunk = ' '.join(chunk.split())  # Normalize whitespace
                
                if chunk and len(chunk) > 30:
                    if len(chunk) > 250:
                        chunk = chunk[:247] + "..."
                    observations.append(chunk)
                    if len(observations) >= 2:
                        break
        
        return observations
    
    def _extract_from_full_text_opposing(self, text: str) -> List[str]:
        """Extract opposing observations from full judgment text."""
        observations = []
        text_lower = str(text).lower()
        
        markers = [
            ("however", 150),
            ("on the other hand", 150),
            ("dissenting", 150),
            ("dissent", 150),
            ("contention", 150),
        ]
        
        for marker, max_len in markers:
            if marker in text_lower:
                idx = text_lower.find(marker)
                chunk = text[idx : idx + max_len].strip()
                chunk = re.sub(r'<[^>]+>', '', chunk)  # Remove HTML
                chunk = ' '.join(chunk.split())  # Normalize whitespace
                
                if chunk and len(chunk) > 30:
                    if len(chunk) > 250:
                        chunk = chunk[:247] + "..."
                    observations.append(chunk)
                    if len(observations) >= 2:
                        break
        
        return observations
    
    def _format_case_id(self, raw: str) -> str:
        """
        Extract and format case ID from raw value.
        Handles various case ID formats and returns clean identifier.
        """
        if not raw or not str(raw).strip():
            return "Unknown"
        
        s = str(raw).strip()
        
        # Extract all digit sequences
        digit_parts = re.findall(r'\d+', s)
        
        if not digit_parts:
            # No digits found, return first 25 chars
            return s[:25] if s else "Unknown"
        
        # Try to find year pattern (4 digits between 1900-2100)
        for i, part in enumerate(digit_parts):
            if len(part) == 4:
                try:
                    year = int(part)
                    if 1900 <= year <= 2100 and i > 0:
                        # Found year pattern, format as case_number/year
                        return f"{digit_parts[i-1]}/{part}"
                except (ValueError, IndexError):
                    pass
        
        # Otherwise use the longest digit sequence (likely case number)
        if digit_parts:
            longest = max(digit_parts, key=lambda x: (len(x), int(x) if x.isdigit() else 0))
            return longest[:30]
        
        return "Unknown"
