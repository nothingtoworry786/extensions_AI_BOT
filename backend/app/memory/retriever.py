"""Context Retriever for RAG (Retrieval-Augmented Generation)."""
from typing import Any, Dict, List, Optional
from app.memory.vector_store import VectorStore
from app.memory.embeddings import EmbeddingService
from app.utils.helpers import chunk_text


class ContextRetriever:
    """Retrieves relevant context from the vector store for RAG."""

    def __init__(self):
        self.vector_store = VectorStore()
        self.embedding_service = EmbeddingService()

    async def retrieve(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant context for a query."""
        # Generate query embedding
        query_embedding = await self.embedding_service.embed_text(query)

        if not query_embedding:
            return []

        # Search vector store
        results = await self.vector_store.similarity_search(
            query_embedding=query_embedding,
            k=k,
            filter=filter,
        )

        return results

    async def index_text(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ) -> List[str]:
        """Index text into the vector store."""
        # Split text into chunks
        chunks = chunk_text(text, chunk_size=chunk_size, overlap=chunk_overlap)

        if not chunks:
            return []

        # Generate embeddings for all chunks
        embeddings = await self.embedding_service.embed_texts(chunks)

        # Create metadata for each chunk
        metadatas = []
        for i, chunk in enumerate(chunks):
            m = (metadata or {}).copy()
            m["chunk_index"] = i
            m["chunk_count"] = len(chunks)
            metadatas.append(m)

        # Store in vector store
        ids = await self.vector_store.add_texts(
            texts=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        return ids

    async def retrieve_with_context(
        self,
        query: str,
        k: int = 5,
    ) -> Dict[str, Any]:
        """Retrieve and format context for LLM prompt."""
        results = await self.retrieve(query, k=k)

        if not results:
            return {
                "context": "",
                "sources": [],
                "has_results": False,
            }

        # Format context
        context_parts = []
        sources = []

        for i, result in enumerate(results, 1):
            context_parts.append(f"[Source {i}] {result['content']}")
            sources.append({
                "index": i,
                "similarity": result["similarity"],
                "metadata": result["metadata"],
            })

        return {
            "context": "\n\n".join(context_parts),
            "sources": sources,
            "has_results": True,
        }
