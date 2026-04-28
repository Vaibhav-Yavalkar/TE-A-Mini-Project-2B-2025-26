"""
LegalMind dataset cleaning script.

Safely cleans and standardizes selected metadata fields while preserving:
- original dataset structure
- original judgment_text
- original legal meaning
"""

from __future__ import annotations

import argparse
import csv
import html
import re
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

try:
    import pandas as pd  # type: ignore
except Exception:  # pragma: no cover - optional dependency in this environment
    pd = None


TARGET_FIELDS = [
    "case_summary",
    "key_issues",
    "decision_outcome",
    "law_sections",
]

OUTPUT_NAME = "final_legal_dataset_cleaned.csv"
MISSING_VALUE = "Not available"

BROKEN_REPLACEMENTS = {
    "\u00a0": " ",
    "\ufeff": "",
    "â€“": "-",
    "â€”": "-",
    "â€˜": "'",
    "â€™": "'",
    'â€œ': '"',
    'â€\x9d': '"',
    "â€¦": "...",
    "Â": "",
}

SUMMARY_HEADER_PATTERNS = [
    r"\bCASE\s+NO[:\s-]*.*?(?=(PETITIONER|RESPONDENT|DATE|BENCH|$))",
    r"\bPETITIONER[:\s-]*.*?(?=(RESPONDENT|DATE|BENCH|$))",
    r"\bRESPONDENT[:\s-]*.*?(?=(DATE|BENCH|$))",
    r"\bDATE\s+OF\s+JUDGMENT[:\s-]*.*?(?=(BENCH|$))",
    r"\bBENCH[:\s-]*.*?$",
]


def _is_missing(value: object) -> bool:
    if value is None:
        return True
    text = str(value).strip()
    return not text or text.lower() in {"nan", "none", "not available", "null"}


def _fix_broken_text(text: str) -> str:
    for source, target in BROKEN_REPLACEMENTS.items():
        text = text.replace(source, target)
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip(" -|,:;")


def clean_text_field(value: object) -> str:
    """Clean generic text fields and normalize placeholders."""
    if _is_missing(value):
        return MISSING_VALUE
    text = _fix_broken_text(str(value))
    return text if text else MISSING_VALUE


def normalize_law_section(section: object) -> str:
    """Normalize a single law section label without inventing new facts."""
    text = clean_text_field(section)
    if text == MISSING_VALUE:
        return ""

    text = re.sub(r"\bsec\.?\b", "Section", text, flags=re.IGNORECASE)
    text = re.sub(r"\bsection\b", "Section", text, flags=re.IGNORECASE)
    text = re.sub(r"\barticle\b", "Article", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip(" ,;")

    if text.lower().startswith("section "):
        text = "Section " + text[8:].strip()
    elif text.lower().startswith("article "):
        text = "Article " + text[8:].strip()
    else:
        text = text[:1].upper() + text[1:] if text else ""

    return text


def clean_law_sections(value: object) -> str:
    """Standardize, deduplicate, and comma-join law sections."""
    if _is_missing(value):
        return MISSING_VALUE

    parts = re.split(r"[;,|]", str(value))
    seen = set()
    cleaned_parts: List[str] = []
    for part in parts:
        cleaned = normalize_law_section(part)
        if not cleaned:
            continue
        lowered = cleaned.lower()
        if lowered not in seen:
            seen.add(lowered)
            cleaned_parts.append(cleaned)

    return ", ".join(cleaned_parts) if cleaned_parts else MISSING_VALUE


def clean_decision_outcome(value: object) -> str:
    """Map decision outcome into stable categories."""
    text = clean_text_field(value)
    if text == MISSING_VALUE:
        return MISSING_VALUE

    normalized = text.lower()
    if "allowed" in normalized or "granted" in normalized:
        return "Allowed"
    if "dismissed" in normalized or "rejected" in normalized or "denied" in normalized:
        return "Dismissed"
    return "Other"


def _split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+|\s*;\s*|\s+\|\s+", text)
    return [part.strip(" -|,:;") for part in parts if part and part.strip(" -|,:;")]


def clean_key_issues(value: object) -> str:
    """Reduce key issues to 2-3 concise readable points."""
    text = clean_text_field(value)
    if text == MISSING_VALUE:
        return MISSING_VALUE

    text = re.sub(r"\b(the\s+)?short\s+but\s+interesting\s+question.*?:", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bissues?\s*(arising|for consideration)?\s*[:\-]\s*", "", text, flags=re.IGNORECASE)
    sentences = _split_sentences(text)

    seen = set()
    concise: List[str] = []
    for sentence in sentences:
        cleaned = re.sub(r"\s+", " ", sentence).strip()
        if len(cleaned) < 15:
            continue
        lowered = cleaned.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        if len(cleaned) > 140:
            cleaned = cleaned[:137].rstrip() + "..."
        concise.append(cleaned)
        if len(concise) == 3:
            break

    return " | ".join(concise) if concise else MISSING_VALUE


def clean_case_summary(value: object) -> str:
    """Keep only concise legal meaning from case summary."""
    text = clean_text_field(value)
    if text == MISSING_VALUE:
        return MISSING_VALUE

    for pattern in SUMMARY_HEADER_PATTERNS:
        text = re.sub(pattern, " ", text, flags=re.IGNORECASE)
    text = re.sub(r"^\s*of\s+\d+\s+", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"\bVs\.\b", "vs.", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip(" -|,:;")

    sentences = _split_sentences(text)
    concise: List[str] = []
    for sentence in sentences:
        cleaned = re.sub(r"\s+", " ", sentence).strip()
        if len(cleaned) < 20:
            continue
        if re.fullmatch(r"[A-Z\s\.,/&()-]+", cleaned):
            continue
        concise.append(cleaned)
        if len(concise) == 3:
            break

    if not concise and text:
        concise = [text[:220].rstrip() + "..." if len(text) > 220 else text]

    summary = " ".join(concise).strip()
    if len(summary) > 280:
        summary = summary[:277].rstrip() + "..."
    return summary if summary else MISSING_VALUE


def clean_row(row: Dict[str, str]) -> Dict[str, str]:
    """Clean a single dataset row without changing structure."""
    cleaned = dict(row)

    for field in row.keys():
        if field == "judgment_text":
            continue
        cleaned[field] = clean_text_field(row.get(field))

    cleaned["case_summary"] = clean_case_summary(row.get("case_summary"))
    cleaned["key_issues"] = clean_key_issues(row.get("key_issues"))
    cleaned["decision_outcome"] = clean_decision_outcome(row.get("decision_outcome"))
    cleaned["law_sections"] = clean_law_sections(row.get("law_sections"))

    return cleaned


def deduplicate_rows(rows: Iterable[Dict[str, str]], field_order: List[str]) -> List[Dict[str, str]]:
    """Remove duplicate rows while preserving order."""
    seen = set()
    unique_rows: List[Dict[str, str]] = []
    for row in rows:
        row_key = tuple(row.get(field, "") for field in field_order)
        if row_key in seen:
            continue
        seen.add(row_key)
        unique_rows.append(row)
    return unique_rows


def read_rows(input_path: Path) -> Tuple[List[Dict[str, str]], List[str], str]:
    """Read CSV rows with safe encoding fallback."""
    for encoding in ("utf-8", "latin-1"):
        try:
            with input_path.open("r", encoding=encoding, newline="") as handle:
                reader = csv.DictReader(handle)
                rows = list(reader)
                return rows, list(reader.fieldnames or []), encoding
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("csv", b"", 0, 1, "Unable to decode dataset")


def write_rows(output_path: Path, rows: List[Dict[str, str]], fieldnames: List[str]) -> None:
    """Write cleaned rows back to CSV with same schema."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def clean_dataset(input_path: Path, output_path: Optional[Path] = None):
    """
    Clean the legal dataset and optionally save it.

    Returns a pandas DataFrame when pandas is available, otherwise the cleaned row list.
    """
    rows, fieldnames, _ = read_rows(input_path)
    if not fieldnames:
        raise ValueError("Input dataset is missing headers")

    cleaned_rows = [clean_row(row) for row in rows]
    cleaned_rows = deduplicate_rows(cleaned_rows, fieldnames)

    if output_path:
        write_rows(output_path, cleaned_rows, fieldnames)

    if pd is not None:
        return pd.DataFrame(cleaned_rows, columns=fieldnames)
    return cleaned_rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and standardize the legal dataset.")
    parser.add_argument(
        "--input",
        default="final_legal_dataset_completed.csv",
        help="Input CSV filename (default: final_legal_dataset_completed.csv)",
    )
    parser.add_argument(
        "--output",
        default=OUTPUT_NAME,
        help=f"Output CSV filename (default: {OUTPUT_NAME})",
    )
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent.parent
    input_path = base_dir / args.input
    output_path = base_dir / args.output

    if not input_path.exists():
        print(f"Error: input file not found: {input_path}")
        sys.exit(1)

    cleaned = clean_dataset(input_path, output_path)

    row_count = len(cleaned.index) if pd is not None and hasattr(cleaned, "index") else len(cleaned)
    print(f"Cleaned dataset saved to: {output_path}")
    print(f"Rows written: {row_count}")


if __name__ == "__main__":
    main()
