import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


class EmbeddingModel:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        self.model_name = model_name
        self._backend = "tfidf"
        self._sentence_transformer = None
        self._vectorizer: TfidfVectorizer | None = None

        try:
            from sentence_transformers import SentenceTransformer

            self._sentence_transformer = SentenceTransformer(model_name)
            self._backend = "sentence_transformer"
        except Exception:
            self._vectorizer = TfidfVectorizer(max_features=2048, ngram_range=(1, 2))

    def fit_transform(self, texts: list[str]) -> np.ndarray:
        if self._backend == "sentence_transformer" and self._sentence_transformer is not None:
            embeddings = self._sentence_transformer.encode(texts, normalize_embeddings=True)
            return np.asarray(embeddings, dtype="float32")

        if self._vectorizer is None:
            self._vectorizer = TfidfVectorizer(max_features=2048, ngram_range=(1, 2))
        matrix = self._vectorizer.fit_transform(texts)
        dense = matrix.toarray()
        normalized = self._normalize_rows(dense)
        return normalized.astype("float32")

    def transform(self, texts: list[str]) -> np.ndarray:
        if self._backend == "sentence_transformer" and self._sentence_transformer is not None:
            embeddings = self._sentence_transformer.encode(texts, normalize_embeddings=True)
            return np.asarray(embeddings, dtype="float32")

        if self._vectorizer is None:
            raise RuntimeError("TF-IDF vectorizer is not fitted. Call fit_transform first.")
        matrix = self._vectorizer.transform(texts)
        dense = matrix.toarray()
        normalized = self._normalize_rows(dense)
        return normalized.astype("float32")

    def _normalize_rows(self, array: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(array, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return array / norms
