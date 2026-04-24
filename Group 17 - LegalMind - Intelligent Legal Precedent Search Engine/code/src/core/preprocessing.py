"""
Text preprocessing pipeline for legal judgments.
Cleans and normalizes unstructured legal text.
"""

import re
from typing import List, Optional

from src.config import get_config


class TextPreprocessor:
    """Clean and tokenize legal judgment text."""

    def __init__(self):
        self.config = get_config()
        self._lowercase = self.config.get("preprocessing.lowercase", True)
        self._remove_urls = self.config.get("preprocessing.remove_urls", True)
        self._remove_html = self.config.get("preprocessing.remove_html", True)
        self._min_word_len = self.config.get("preprocessing.min_word_length", 2)
        self._max_doc_len = self.config.get("preprocessing.max_doc_length", 50000)
        self._custom_stopwords = set(
            self.config.get("preprocessing.custom_stopwords", [])
        )
        try:
            from nltk.corpus import stopwords
            self._stopwords = set(stopwords.words("english")) | self._custom_stopwords
        except LookupError:
            self._stopwords = self._custom_stopwords

    def clean(self, text: str) -> str:
        """Clean raw judgment text."""
        if not isinstance(text, str) or not text.strip():
            return ""

        t = text.strip()
        if self._remove_urls:
            t = re.sub(r"https?://\S+|www\.\S+", " ", t, flags=re.I)
        if self._remove_html:
            t = re.sub(r"<[^>]+>", " ", t)
        t = re.sub(r"[^\w\s\-\./]", " ", t)
        t = re.sub(r"\s+", " ", t)
        if self._lowercase:
            t = t.lower()
        t = t.strip()
        if self._max_doc_len and len(t) > self._max_doc_len:
            t = t[: self._max_doc_len]
        return t

    def tokenize(self, text: str) -> List[str]:
        """Tokenize cleaned text, filter stopwords."""
        cleaned = self.clean(text)
        tokens = re.findall(r"\b[a-z0-9\-]+\b", cleaned.lower())
        filtered = [
            t for t in tokens
            if len(t) >= self._min_word_len and t not in self._stopwords
        ]
        return filtered

    def preprocess_for_tfidf(self, text: str) -> str:
        """Return cleaned string suitable for TfidfVectorizer."""
        return self.clean(text)
