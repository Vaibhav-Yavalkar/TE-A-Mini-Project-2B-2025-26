"""
Data loader for LegalMind.
Loads and validates the raw legal dataset.
"""

import re
from pathlib import Path
from typing import Optional

import pandas as pd

from src.config import get_config


class LegalDatasetLoader:
    """Load and validate legal judgment dataset."""

    def __init__(self, data_path: Optional[Path] = None):
        self.config = get_config()
        base = self.config.base_dir
        configured = data_path or base / self.config.get("paths.raw_dataset", "final_legal_dataset_completed.csv")

        candidate_paths = [
            configured,
            base / "final_legal_dataset_completed.csv",
            base / "final_legal_dataset_cleaned.csv",
            base / "final_legal_dataset.csv",
        ]

        self._path = configured
        for candidate in candidate_paths:
            if candidate.exists():
                self._path = candidate
                break
        self._df: Optional[pd.DataFrame] = None

    def load(self) -> pd.DataFrame:
        """Load dataset from CSV. Handles multiline judgment text."""
        if self._df is not None:
            return self._df

        if not self._path.exists():
            raise FileNotFoundError(f"Dataset not found: {self._path}")

        # Try UTF-8 first; fallback to latin-1 for legal text with special chars
        try:
            self._df = pd.read_csv(
                self._path,
                encoding="utf-8",
                on_bad_lines="skip",
                low_memory=False,
            )
        except UnicodeDecodeError:
            self._df = pd.read_csv(
                self._path,
                encoding="latin-1",
                on_bad_lines="skip",
                low_memory=False,
            )
        
        # If we loaded the cleaned dataset (no metadata), try to load completed dataset
        if self._path.name == "final_legal_dataset_cleaned.csv" or len(self._df.columns) <= 6:
            completed_path = self.config.base_dir / "final_legal_dataset_completed.csv"
            if completed_path.exists():
                try:
                    print(f"Switching to completed dataset for full metadata...")
                    self._df = pd.read_csv(
                        completed_path,
                        encoding="latin-1",
                        on_bad_lines="skip",
                        low_memory=False,
                    )
                    self._path = completed_path
                    print(f"Loaded completed dataset with {len(self._df.columns)} columns")
                except Exception as e:
                    print(f"Could not load completed dataset: {e}")
                    
        self._validate()
        return self._df

    def _validate(self) -> None:
        """Basic schema validation."""
        required = ["case_id", "judgment_text"]
        for col in required:
            if col not in self._df.columns:
                raise ValueError(f"Missing required column: {col}")
        self._df = self._df.dropna(subset=["judgment_text"])

    def get_texts(self) -> list[str]:
        """Return list of judgment texts for indexing."""
        df = self.load()
        return df["judgment_text"].astype(str).tolist()

    def get_metadata(self) -> pd.DataFrame:
        """Return metadata (case_id, year, topic, text_length, citation_count) for retrieval."""
        df = self.load()
        # Collect a richer set of metadata columns if available in dataset
        meta_cols = [
            "case_id",
            "judgment_year",
            "judgment_date",
            "petitioner",
            "respondent",
            "case_summary",
            "key_issues",
            "decision_outcome",
            "law_sections",
            "legal_topic",
            "text_length",
            "citation_count",
        ]
        cols = [c for c in meta_cols if c in df.columns]
        return df[cols].copy() if cols else df[["case_id"]].copy()

    def get_unique_years(self) -> list:
        """Return sorted unique years from dataset (for filter dropdown)."""
        df = self.load()
        col = "judgment_year" if "judgment_year" in df.columns else "judgment_date"
        if col not in df.columns:
            return []
        vals = df[col].dropna().astype(str)
        years = set()
        for v in vals:
            try:
                y = int(float(str(v).strip()))
                if 1900 <= y <= 2100:
                    years.add(y)
            except (ValueError, TypeError):
                # Try extracting 4-digit year
                m = re.search(r"\d{4}", str(v))
                if m:
                    y = int(m.group())
                    if 1900 <= y <= 2100:
                        years.add(y)
        return [str(y) for y in sorted(years)]

    def get_unique_topics(self) -> list:
        """Return sorted unique legal topics from dataset (for filter dropdown)."""
        df = self.load()
        if "legal_topic" not in df.columns:
            return []
        topics = df["legal_topic"].dropna().astype(str).str.strip().unique()
        return sorted({t for t in topics if t and t.lower() != "nan"})
