"""
PDF extraction helpers for LegalMind.
"""

from io import BytesIO
from typing import Tuple


def extract_text_from_pdf_bytes(file_bytes: bytes) -> Tuple[str, str]:
    """
    Extract text from PDF bytes.
    Returns (text, extractor_name) and raises ImportError if no PDF parser exists.
    """
    if not file_bytes:
        return "", "empty"

    try:
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(file_bytes))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        return text.strip(), "pypdf"
    except ImportError:
        pass

    try:
        from PyPDF2 import PdfReader

        reader = PdfReader(BytesIO(file_bytes))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        return text.strip(), "PyPDF2"
    except ImportError as exc:
        raise ImportError("Install pypdf or PyPDF2 to enable PDF upload.") from exc
