import faiss
import numpy as np

from app.core.models import DocumentChunk, RetrievalResult


class FaissVectorStore:
    def __init__(self, embedding_dim: int) -> None:
        self.index = faiss.IndexFlatIP(embedding_dim)
        self.chunks: list[DocumentChunk] = []

    def add(self, chunks: list[DocumentChunk], embeddings: np.ndarray) -> None:
        self.chunks.extend(chunks)
        self.index.add(embeddings)

    def search(self, query_embedding: np.ndarray, top_k: int) -> list[RetrievalResult]:
        scores, indices = self.index.search(query_embedding, top_k)
        results: list[RetrievalResult] = []
        for score, idx in zip(scores[0], indices[0], strict=False):
            if idx == -1:
                continue
            results.append(RetrievalResult(chunk=self.chunks[idx], score=float(score)))
        return results
