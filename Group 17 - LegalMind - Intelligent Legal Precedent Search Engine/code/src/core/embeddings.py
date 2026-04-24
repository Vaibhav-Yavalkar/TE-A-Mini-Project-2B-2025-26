import numpy as np
try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

class EmbeddingProvider:
    """Base class/Interface for embedding extractors."""
    def fit(self, texts: list[str]) -> np.ndarray:
        raise NotImplementedError

    def transform(self, texts: list[str]) -> np.ndarray:
        raise NotImplementedError

    def transform_single(self, text: str) -> np.ndarray:
        raise NotImplementedError


class LegalBertExtractor(EmbeddingProvider):
    """
    Sentence-Transformers wrapper for generating dense embeddings 
    from Legal-BERT or similar models.
    """
    def __init__(self, model_name: str = "nlpaueb/legal-bert-base-uncased"):
        if SentenceTransformer is None:
            raise ImportError(
                "Please install sentence-transformers to use LegalBertExtractor: "
                "pip install sentence-transformers"
            )
        self.model_name = model_name
        self.model = SentenceTransformer(self.model_name)

    def fit(self, texts: list[str]) -> np.ndarray:
        """
        For a deep learning model, fit essentially means generating the embeddings.
        No training is done here.
        """
        return self.transform(texts)

    def transform(self, texts: list[str]) -> np.ndarray:
        """Encode a list of texts into dense vectors."""
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings

    def transform_single(self, text: str) -> np.ndarray:
        """Encode a single text into a shape (1, hidden_dim)."""
        embed = self.model.encode(text)
        return embed.reshape(1, -1)
