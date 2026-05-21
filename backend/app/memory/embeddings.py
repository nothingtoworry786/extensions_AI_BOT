"""Embedding Service for generating text embeddings.

Generates vector embeddings using sentence-transformers that can be stored
in PostgreSQL with pgvector for semantic search and retrieval.
"""
from typing import List, Optional
import numpy as np
from app.config import settings


class EmbeddingService:
    """Service for generating text embeddings using sentence transformers.

    The output dimension should match settings.vector_embedding_dim (default 384
    for all-MiniLM-L6-v2) for compatibility with pgvector.
    """

    _model = None

    async def initialize(self):
        """Lazy-load the embedding model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(settings.embedding_model)
            except ImportError:
                pass

    async def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text.

        Returns a list of floats with dimension matching settings.vector_embedding_dim.
        """
        if not text:
            return []

        if self._model is None:
            await self.initialize()

        if self._model:
            embedding = self._model.encode(text, show_progress_bar=False)
            return embedding.tolist()

        # Fallback: simple deterministic embedding
        return self._simple_embed(text)

    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        if not texts:
            return []

        if self._model is None:
            await self.initialize()

        if self._model:
            embeddings = self._model.encode(texts, show_progress_bar=False)
            return embeddings.tolist()

        return [self._simple_embed(t) for t in texts]

    def _simple_embed(self, text: str) -> List[float]:
        """Simple fallback embedding using character-level features.

        Produces a fixed-size vector of dimension settings.vector_embedding_dim.
        """
        import hashlib
        dim = settings.vector_embedding_dim
        words = text.lower().split()[:100]
        vec = np.zeros(dim)
        for i, word in enumerate(words):
            h = hashlib.md5(word.encode()).digest()
            for j in range(min(dim, len(h) * 8)):
                vec[j] += (h[j // 8] >> (j % 8)) & 1
        if np.any(vec):
            vec = vec / np.linalg.norm(vec)
        return vec.tolist()

    async def compute_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Compute cosine similarity between two embeddings."""
        if not embedding1 or not embedding2:
            return 0.0
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        if np.linalg.norm(vec1) == 0 or np.linalg.norm(vec2) == 0:
            return 0.0
        return float(np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2)))
