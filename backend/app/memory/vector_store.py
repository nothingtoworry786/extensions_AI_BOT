"""Vector Store for semantic search and retrieval using pgvector.

Provides:
- pgvector-based vector storage in PostgreSQL
- Cosine similarity search
- Metadata filtering
- Text chunking and embedding pipeline integration
"""
from typing import Any, Dict, List, Optional
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, JSON, select, text, func
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Base, get_db
from app.config import settings
from app.memory.embeddings import EmbeddingService


class VectorDocument(Base):
    """PostgreSQL table with pgvector support for storing embeddings."""
    __tablename__ = "vector_documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(settings.vector_embedding_dim), nullable=True)
    metadata_json = Column(JSON, default=dict)  # renamed from 'metadata' (reserved in DeclarativeBase)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    source_url = Column(String(2048), nullable=True)
    source_type = Column(String(50), nullable=True)  # article, video, pdf, lecture, note, etc.
    chunk_index = Column(Float, default=0)
    token_count = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<VectorDocument {self.id}: {self.content[:50]}>"


class VectorStore:
    """pgvector-based vector store for storing and retrieving embeddings.

    Uses PostgreSQL's pgvector extension for efficient similarity search.
    All operations are async using SQLAlchemy async sessions.
    """

    def __init__(self):
        self.embedding_service = EmbeddingService()

    async def _execute_vector_search(
        self,
        session: AsyncSession,
        query_embedding: List[float],
        k: int = 5,
        filter_conditions: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Execute a cosine similarity search using pgvector's <=> operator.

        Falls back to manual similarity computation if the vector extension
        operators are not available.
        """
        embedding_str = f"[{','.join(str(v) for v in query_embedding)}]"

        # Build WHERE clause
        where_parts = []
        params: Dict[str, Any] = {}
        if filter_conditions:
            for key, value in filter_conditions.items():
                if key == "user_id":
                    where_parts.append(f"vd.user_id = :user_id")
                    params["user_id"] = value
                elif key == "source_type":
                    where_parts.append(f"vd.source_type = :source_type")
                    params["source_type"] = value
                elif key == "source_url":
                    where_parts.append(f"vd.source_url = :source_url")
                    params["source_url"] = value

        where_clause = " AND ".join(where_parts) if where_parts else "TRUE"

        # Use pgvector cosine distance operator (<=>) directly
        # The embedding column is already vector(384) type via pgvector.sqlalchemy.Vector
        query = text(f"""
            SELECT
                vd.id,
                vd.content,
                vd.metadata_json,
                vd.source_url,
                vd.source_type,
                vd.chunk_index,
                vd.created_at,
                1 - (vd.embedding <=> :embedding::vector) AS similarity
            FROM vector_documents vd
            WHERE {where_clause}
              AND vd.embedding IS NOT NULL
            ORDER BY vd.embedding <=> :embedding::vector
            LIMIT :k
        """)

        result = await session.execute(
            query,
            {
                "embedding": embedding_str,
                "k": k,
                **params,
            }
        )
        rows = result.fetchall()

        return [
            {
                "id": str(row[0]),
                "content": row[1],
                "metadata": row[2] or {},
                "source_url": row[3],
                "source_type": row[4],
                "chunk_index": row[5] or 0,
                "created_at": row[6].isoformat() if row[6] else "",
                "similarity": float(row[7]) if row[7] else 0.0,
            }
            for row in rows
        ]

    async def add_texts(
        self,
        texts: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None,
        user_id: Optional[str] = None,
    ) -> List[str]:
        """Add texts with embeddings to the pgvector store."""
        if metadatas is None:
            metadatas = [{} for _ in range(len(texts))]
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in range(len(texts))]

        # We need a session outside the request context
        async for session in get_db():
            try:
                for i, (text_content, embedding, meta) in enumerate(zip(texts, embeddings, metadatas)):
                    if "created_at" not in meta:
                        meta["created_at"] = datetime.utcnow().isoformat()

                    doc = VectorDocument(
                        id=uuid.UUID(ids[i]),
                        content=text_content,
                        embedding=embedding,  # pgvector.sqlalchemy.Vector handles the type
                        metadata_json=meta,
                        user_id=uuid.UUID(user_id) if user_id else None,
                        source_url=meta.get("source_url"),
                        source_type=meta.get("source_type"),
                        chunk_index=meta.get("chunk_index", 0),
                        token_count=len(text_content.split()),
                    )

                    session.add(doc)

                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
            break  # Only use one session

        return ids

    async def similarity_search(
        self,
        query_embedding: List[float],
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Search for similar texts by embedding using pgvector similarity search."""
        async for session in get_db():
            try:
                results = await self._execute_vector_search(
                    session=session,
                    query_embedding=query_embedding,
                    k=k,
                    filter_conditions=filter,
                )
                return results
            finally:
                await session.close()
        return []

    async def search_by_text(
        self,
        query_text: str,
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Search for similar texts by generating an embedding from the query text."""
        query_embedding = await self.embedding_service.embed_text(query_text)
        if not query_embedding:
            return []
        return await self.similarity_search(query_embedding, k=k, filter=filter)

    async def delete(self, ids: List[str]) -> None:
        """Delete entries by IDs."""
        async for session in get_db():
            try:
                uuid_ids = [uuid.UUID(id_str) for id_str in ids]
                stmt = select(VectorDocument).where(VectorDocument.id.in_(uuid_ids))
                result = await session.execute(stmt)
                docs = result.scalars().all()
                for doc in docs:
                    await session.delete(doc)
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    async def delete_by_user(self, user_id: str) -> None:
        """Delete all vector entries for a given user."""
        async for session in get_db():
            try:
                stmt = select(VectorDocument).where(
                    VectorDocument.user_id == uuid.UUID(user_id)
                )
                result = await session.execute(stmt)
                docs = result.scalars().all()
                for doc in docs:
                    await session.delete(doc)
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    async def count(self) -> int:
        """Get the number of entries in the vector store."""
        async for session in get_db():
            try:
                result = await session.execute(
                    select(func.count()).select_from(VectorDocument)
                )
                return result.scalar() or 0
            finally:
                await session.close()
        return 0

    async def get_by_user(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """Get all vector entries for a given user."""
        async for session in get_db():
            try:
                stmt = (
                    select(VectorDocument)
                    .where(VectorDocument.user_id == uuid.UUID(user_id))
                    .order_by(VectorDocument.created_at.desc())
                    .offset(offset)
                    .limit(limit)
                )
                result = await session.execute(stmt)
                docs = result.scalars().all()

                return [
                    {
                        "id": str(doc.id),
                        "content": doc.content[:200],
                        "source_url": doc.source_url,
                        "source_type": doc.source_type,
                        "metadata": doc.metadata_json,
                        "created_at": doc.created_at.isoformat() if doc.created_at else "",
                    }
                    for doc in docs
                ]
            finally:
                await session.close()
        return []
