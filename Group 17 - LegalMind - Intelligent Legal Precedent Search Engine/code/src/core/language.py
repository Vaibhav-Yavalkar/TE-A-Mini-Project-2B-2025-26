from fnmatch import translate
from typing import Dict

# Very rudimentary language detector and mock-translator stub
# Production requires Google Translate API, DeepL, or local HuggingFace translation models.

def detect_language(text: str) -> str:
    """
    Simple heuristic checking for Devanagari script characters (Hindi).
    Fallback to English.
    """
    hindi_chars = 0
    # Range for Devanagari is \u0900 to \u097F
    for char in text:
        if '\u0900' <= char <= '\u097F':
            hindi_chars += 1
            
    # If more than 5 hindi characters, classify as hindi
    if hindi_chars > 5:
        return "hi"
    return "en"

class MultilingualPipeline:
    def __init__(self):
        # A real implementation would load mbart, mBART-50, Google Translator API etc.
        self.supported_langs = ["en", "hi"]
        
    def translate_to_english(self, text: str) -> str:
        lang = detect_language(text)
        if lang == "en":
            return text
            
        return "[Hindi Translation Required] " + text

    def process_query(self, query: str) -> Dict[str, str]:
        """Takes a raw query and ensures it is translated to English for the main engine."""
        lang = detect_language(query)
        english_query = self.translate_to_english(query)
        
        return {
            "original_query": query,
            "detected_language": lang,
            "processed_query_en": english_query
        }
