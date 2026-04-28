"""Train the optional learned relevance reranker for LegalMind."""

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import get_config
from src.core.bm25 import BM25Retriever
from src.core.feature_extraction import TfidfExtractor
from src.data.loader import LegalDatasetLoader
from src.retrieval.graph import CitationGraph
from src.retrieval.reranker import (
    LegalRelevanceReranker,
    build_feature_row,
    build_query_text_from_row,
    parse_law_sections,
    tokenize_text,
)


def normalize_scores(values: np.ndarray) -> np.ndarray:
    """Scale scores to [0, 1] for stable training features."""
    array = np.asarray(values, dtype=float)
    if array.size == 0:
        return array
    max_value = float(np.max(array))
    min_value = float(np.min(array))
    if np.isclose(max_value, min_value):
        return np.zeros_like(array)
    return (array - min_value) / (max_value - min_value)


def build_topic_index(df) -> Dict[str, List[int]]:
    """Group row indices by legal topic."""
    topic_index: Dict[str, List[int]] = {}
    for idx, row in df.iterrows():
        topic = str(row.get("legal_topic", "")).strip().lower()
        if topic:
            topic_index.setdefault(topic, []).append(int(idx))
    return topic_index


def choose_positive_indices(
    df,
    idx: int,
    hybrid_scores: np.ndarray,
    graph: CitationGraph,
    case_id_to_index: Dict[str, int],
    topic_index: Dict[str, List[int]],
    positives_per_query: int,
) -> List[int]:
    """Select pseudo-positive pairs using graph links and structured similarity."""
    row = df.iloc[idx]
    source_case_id = str(row.get("case_id", "")).strip()
    topic = str(row.get("legal_topic", "")).strip().lower()
    query_laws = set(parse_law_sections(row.get("law_sections", "")))

    positive_candidates = set()
    if source_case_id in graph.graph:
        for neighbor in graph.graph.successors(source_case_id):
            mapped = case_id_to_index.get(neighbor)
            if mapped is not None and mapped != idx:
                positive_candidates.add(mapped)
        for neighbor in graph.graph.predecessors(source_case_id):
            mapped = case_id_to_index.get(neighbor)
            if mapped is not None and mapped != idx:
                positive_candidates.add(mapped)

    if topic:
        for candidate_idx in topic_index.get(topic, []):
            if candidate_idx == idx:
                continue
            candidate_laws = set(parse_law_sections(df.iloc[candidate_idx].get("law_sections", "")))
            if query_laws and candidate_laws and query_laws.intersection(candidate_laws):
                positive_candidates.add(candidate_idx)

    if not positive_candidates and topic:
        ranked_topic_matches = sorted(
            [candidate_idx for candidate_idx in topic_index.get(topic, []) if candidate_idx != idx],
            key=lambda candidate_idx: float(hybrid_scores[candidate_idx]),
            reverse=True,
        )
        positive_candidates.update(ranked_topic_matches[:1])

    ranked = sorted(positive_candidates, key=lambda candidate_idx: float(hybrid_scores[candidate_idx]), reverse=True)
    return ranked[:positives_per_query]


def choose_negative_indices(
    df,
    idx: int,
    hybrid_scores: np.ndarray,
    positive_indices: Sequence[int],
    negatives_per_query: int,
) -> List[int]:
    """Select hard negatives from high-ranked but unlabeled candidates."""
    positive_set = set(int(candidate_idx) for candidate_idx in positive_indices)
    negative_indices: List[int] = []

    for candidate_idx in np.argsort(-hybrid_scores):
        candidate_idx = int(candidate_idx)
        if candidate_idx == idx or candidate_idx in positive_set:
            continue
        negative_indices.append(candidate_idx)
        if len(negative_indices) >= negatives_per_query:
            break

    return negative_indices


def build_training_examples(
    df,
    doc_matrix,
    bm25: BM25Retriever,
    graph: CitationGraph,
    max_queries: int,
    positives_per_query: int,
    negatives_per_query: int,
) -> Tuple[List[Dict[str, float]], List[int]]:
    """Construct pseudo-labeled pair features from the existing dataset."""
    feature_rows: List[Dict[str, float]] = []
    labels: List[int] = []

    case_id_to_index = {str(row.get("case_id", "")).strip(): int(idx) for idx, row in df.iterrows()}
    topic_index = build_topic_index(df)

    candidate_query_indices = []
    for idx, row in df.iterrows():
        query_text = build_query_text_from_row(row)
        if len(query_text) >= 30:
            candidate_query_indices.append(int(idx))

    if len(candidate_query_indices) > max_queries:
        rng = np.random.default_rng(42)
        candidate_query_indices = sorted(rng.choice(candidate_query_indices, size=max_queries, replace=False).tolist())

    for idx in candidate_query_indices:
        row = df.iloc[idx]
        query_text = build_query_text_from_row(row)
        query_terms = tokenize_text(query_text)
        query_law_sections = parse_law_sections(row.get("law_sections", ""))
        query_vector = doc_matrix[idx : idx + 1]

        cosine_scores = cosine_similarity(query_vector, doc_matrix).flatten()
        bm25_scores = bm25.score(query_text)
        cosine_norm = normalize_scores(cosine_scores)
        bm25_norm = normalize_scores(bm25_scores)
        hybrid_scores = 0.65 * cosine_norm + 0.35 * bm25_norm

        positive_indices = choose_positive_indices(
            df=df,
            idx=idx,
            hybrid_scores=hybrid_scores,
            graph=graph,
            case_id_to_index=case_id_to_index,
            topic_index=topic_index,
            positives_per_query=positives_per_query,
        )
        if not positive_indices:
            continue

        negative_indices = choose_negative_indices(
            df=df,
            idx=idx,
            hybrid_scores=hybrid_scores,
            positive_indices=positive_indices,
            negatives_per_query=negatives_per_query,
        )
        source_case_id = str(row.get("case_id", "")).strip()
        source_topic = str(row.get("legal_topic", "")).strip().lower()

        for label, candidate_indices in ((1, positive_indices), (0, negative_indices)):
            for candidate_idx in candidate_indices:
                candidate_row = df.iloc[int(candidate_idx)]
                candidate_case_id = str(candidate_row.get("case_id", "")).strip()
                candidate_topic = str(candidate_row.get("legal_topic", "")).strip().lower()
                candidate_laws = parse_law_sections(candidate_row.get("law_sections", ""))
                law_overlap = len(set(query_law_sections).intersection(candidate_laws))
                graph_features = graph.get_case_graph_features(candidate_case_id)
                connection_bonus = graph.connection_bonus(source_case_id, candidate_case_id)
                citation_bonus = min(float(graph_features.get("authority_score", 0.0)), 1.0) * 0.08 + connection_bonus
                feature_rows.append(
                    build_feature_row(
                        query_terms=query_terms,
                        query_law_sections=query_law_sections,
                        candidate_row=candidate_row,
                        base_scores={
                            "hybrid_similarity": float(hybrid_scores[int(candidate_idx)]),
                            "cosine_similarity": float(cosine_norm[int(candidate_idx)]),
                            "bm25_score": float(bm25_norm[int(candidate_idx)]),
                            "law_overlap": float(law_overlap),
                            "topic_bonus": 0.25 if source_topic and source_topic == candidate_topic else 0.0,
                            "connection_bonus": float(connection_bonus),
                            "citation_bonus": float(citation_bonus),
                        },
                        graph_features=graph_features,
                    )
                )
                labels.append(label)

    return feature_rows, labels


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the optional LegalMind relevance reranker.")
    parser.add_argument("--max-queries", type=int, default=None, help="Maximum number of query cases to sample.")
    parser.add_argument("--output", type=str, default=None, help="Optional override for model output path.")
    args = parser.parse_args()

    config = get_config()
    loader = LegalDatasetLoader()
    df = loader.load().reset_index(drop=True)
    texts = df["judgment_text"].astype(str).tolist()

    tfidf = TfidfExtractor()
    doc_matrix = tfidf.fit(texts)
    bm25 = BM25Retriever()
    bm25.fit(texts)

    citation_graph = CitationGraph()
    citation_graph.build_from_dataframe(df)

    max_queries = args.max_queries or int(config.get("reranker.training_queries", 300))
    positives_per_query = int(config.get("reranker.positives_per_query", 3))
    negatives_per_query = int(config.get("reranker.negatives_per_query", 5))

    feature_rows, labels = build_training_examples(
        df=df,
        doc_matrix=doc_matrix,
        bm25=bm25,
        graph=citation_graph,
        max_queries=max_queries,
        positives_per_query=positives_per_query,
        negatives_per_query=negatives_per_query,
    )

    if len(feature_rows) < 50 or len(set(labels)) < 2:
        raise RuntimeError("Not enough pseudo-labeled examples were generated to train the reranker.")

    indices = np.arange(len(labels))
    train_idx, test_idx = train_test_split(
        indices,
        test_size=0.2,
        random_state=42,
        stratify=np.asarray(labels, dtype=int),
    )

    train_rows = [feature_rows[int(idx)] for idx in train_idx]
    train_labels = [int(labels[int(idx)]) for idx in train_idx]
    test_rows = [feature_rows[int(idx)] for idx in test_idx]
    test_labels = np.asarray([int(labels[int(idx)]) for idx in test_idx], dtype=int)

    reranker = LegalRelevanceReranker(metadata={"labeling": "pseudo-supervised"})
    reranker.fit(train_rows, train_labels)
    test_scores = reranker.predict_scores(test_rows)
    test_preds = (test_scores >= 0.5).astype(int)

    metrics = {
        "train_examples": int(len(train_rows)),
        "test_examples": int(len(test_rows)),
        "accuracy": float(accuracy_score(test_labels, test_preds)),
        "precision": float(precision_score(test_labels, test_preds, zero_division=0)),
        "recall": float(recall_score(test_labels, test_preds, zero_division=0)),
        "f1": float(f1_score(test_labels, test_preds, zero_division=0)),
        "roc_auc": float(roc_auc_score(test_labels, test_scores)) if len(np.unique(test_labels)) > 1 else 0.0,
    }
    reranker.metadata.update(metrics)

    output_path = Path(args.output) if args.output else config.base_dir / config.get(
        "reranker.model_path",
        "models/legal_relevance_reranker.joblib",
    )
    reranker.save(output_path)

    print("Reranker trained and saved successfully.")
    for key, value in metrics.items():
        if isinstance(value, float):
            print(f"{key}: {value:.4f}")
        else:
            print(f"{key}: {value}")
    print(f"model_path: {output_path}")


if __name__ == "__main__":
    main()
