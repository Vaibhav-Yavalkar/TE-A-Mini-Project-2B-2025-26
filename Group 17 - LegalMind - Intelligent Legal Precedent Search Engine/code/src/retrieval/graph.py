"""
Citation graph utilities for LegalMind.
Builds an inferred precedent graph from citation strings found in judgments.
"""

import re
from typing import Dict, List, Optional, Set

import networkx as nx
import pandas as pd


CITATION_PATTERNS = [
    r"\b\d{4}\s+AIR\s+\d+\b",
    r"\b\d{4}\s+SCC\s*\(\d+\)\s*\d+\b",
    r"\bJT\s+\d{4}\s*\(\d+\)\s*\d+\b",
    r"\b\d{4}\s+SCALE\s*\(\d+\)\s*\d+\b",
    r"\b\d{4}\s+SCR\s*\(\d+\)\s*\d+\b",
]


def _normalize_citation(text: str) -> str:
    """Normalize citation strings for consistent matching."""
    return re.sub(r"\s+", " ", str(text).strip().upper())


def extract_citation_strings(text: str) -> List[str]:
    """Extract common Indian legal citation strings from judgment text."""
    if not isinstance(text, str) or not text.strip():
        return []

    citations: List[str] = []
    for pattern in CITATION_PATTERNS:
        for match in re.findall(pattern, text, flags=re.IGNORECASE):
            normalized = _normalize_citation(match)
            if normalized and normalized not in citations:
                citations.append(normalized)
    return citations


class CitationGraph:
    """
    Builds an inferred citation graph from case citation strings embedded in judgments.
    Nodes represent case_ids and edges point from citing case to cited precedent.
    """

    def __init__(self):
        self.graph = nx.DiGraph()
        self._citation_lookup: Dict[str, Set[str]] = {}
        self._pagerank: Dict[str, float] = {}

    def build_from_dataframe(self, df: pd.DataFrame):
        """Build graph using citation strings found in the dataset."""
        self.graph.clear()
        self._citation_lookup = {}
        self._pagerank = {}

        if "case_id" not in df.columns or "judgment_text" not in df.columns:
            return

        case_citations: Dict[str, Set[str]] = {}
        for _, row in df.iterrows():
            case_id = str(row.get("case_id", "")).strip()
            if not case_id:
                continue

            topic = str(row.get("legal_topic", "")).strip()
            citation_count = row.get("citation_count", 0)
            self.graph.add_node(case_id, topic=topic, citation_count=citation_count)

            text = str(row.get("judgment_text", "") or "")
            own_citations = set(extract_citation_strings(text[:4000]))
            case_citations[case_id] = own_citations
            for citation in own_citations:
                self._citation_lookup.setdefault(citation, set()).add(case_id)

        for _, row in df.iterrows():
            source_case_id = str(row.get("case_id", "")).strip()
            if not source_case_id:
                continue

            text = str(row.get("judgment_text", "") or "")
            mentioned_citations = set(extract_citation_strings(text))
            for citation in mentioned_citations:
                for target_case_id in self._citation_lookup.get(citation, set()):
                    if target_case_id == source_case_id:
                        continue
                    self.graph.add_edge(source_case_id, target_case_id, citation=citation)

        if self.graph.number_of_nodes() > 0 and self.graph.number_of_edges() > 0:
            self._pagerank = nx.pagerank(self.graph, alpha=0.85)
        else:
            self._pagerank = {node: 0.0 for node in self.graph.nodes}

    def get_case_graph_features(self, case_id: str) -> Dict[str, float]:
        """Return graph metrics used for reranking."""
        if case_id not in self.graph:
            return {
                "in_degree": 0.0,
                "out_degree": 0.0,
                "pagerank": 0.0,
                "authority_score": 0.0,
            }

        in_degree = float(self.graph.in_degree(case_id))
        out_degree = float(self.graph.out_degree(case_id))
        pagerank = float(self._pagerank.get(case_id, 0.0))
        authority_score = pagerank + min(in_degree, 10.0) / 10.0
        return {
            "in_degree": in_degree,
            "out_degree": out_degree,
            "pagerank": pagerank,
            "authority_score": authority_score,
        }

    def find_connection_path(self, start_case_id: str, target_case_id: str, max_hops: int = 4) -> List[str]:
        """Return a short precedent path when one exists."""
        if start_case_id not in self.graph or target_case_id not in self.graph:
            return []

        try:
            path = nx.shortest_path(self.graph, start_case_id, target_case_id)
            return path if len(path) <= max_hops else []
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []

    def connection_bonus(self, seed_case_id: Optional[str], candidate_case_id: str) -> float:
        """Score how tightly connected a candidate is to the seed result."""
        if not seed_case_id or seed_case_id == candidate_case_id:
            return 0.0

        path = self.find_connection_path(seed_case_id, candidate_case_id, max_hops=3)
        if not path:
            return 0.0
        return max(0.0, 0.12 - 0.03 * (len(path) - 2))
