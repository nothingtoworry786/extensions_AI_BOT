"""Session Memory for maintaining conversation state and context using PostgreSQL.

Provides:
- Session-level memory stored in PostgreSQL (no Redis dependency)
- Conversation history persistence
- Page context storage
- Tool result caching
- Session summaries
"""
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import json
import uuid

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON, select, desc, delete
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import relationship

from app.database import Base, get_db


class SessionStore(Base):
    """PostgreSQL table for session-level key-value storage.
    
    Replaces Redis-based session caching with persistent PostgreSQL storage.
    Each row represents a session context entry with a TTL-like expiry.
    """
    __tablename__ = "session_store"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(String(255), nullable=False, index=True)
    key = Column(String(255), nullable=False)
    value = Column(Text, nullable=False)  # JSON-encoded value
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<SessionStore {self.session_id}:{self.key}>"


class ConversationHistory(Base):
    """PostgreSQL table for session-level conversation message history.
    
    Replaces Redis list-based message storage with persistent PostgreSQL storage.
    """
    __tablename__ = "session_conversation_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(String(255), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<ConversationHistory {self.session_id}:{self.role}>"


class SessionMemory:
    """Manages session-level memory using PostgreSQL for storage.

    Provides the same interface as the original Redis-backed session memory,
    but uses PostgreSQL tables instead.
    """

    def __init__(self, session_id: Optional[str] = None):
        self.session_id = session_id or str(uuid.uuid4())

    async def _execute_with_session(self, callback, is_read: bool = True):
        """Execute a database operation using the async session."""
        async for session in get_db():
            try:
                result = await callback(session)
                if not is_read:
                    await session.commit()
                return result
            except Exception:
                if not is_read:
                    await session.rollback()
                raise
            finally:
                await session.close()

    # ── Context Storage ──

    async def store_context(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Store context data with TTL (in seconds)."""
        async def _store(session: AsyncSession):
            # Delete existing entry for same session/key
            stmt = delete(SessionStore).where(
                SessionStore.session_id == self.session_id,
                SessionStore.key == f"context:{key}",
            )
            await session.execute(stmt)

            expires = datetime.utcnow() + timedelta(seconds=ttl)
            entry = SessionStore(
                session_id=self.session_id,
                key=f"context:{key}",
                value=json.dumps(value, default=str),
                expires_at=expires,
            )
            session.add(entry)

        await self._execute_with_session(_store, is_read=False)

    async def get_context(self, key: str) -> Optional[Any]:
        """Retrieve context data."""
        async def _get(session: AsyncSession):
            stmt = select(SessionStore).where(
                SessionStore.session_id == self.session_id,
                SessionStore.key == f"context:{key}",
            )
            result = await session.execute(stmt)
            entry = result.scalar_one_or_none()

            if entry is None:
                return None

            # Check expiry
            if entry.expires_at and entry.expires_at < datetime.utcnow():
                await session.delete(entry)
                await session.commit()
                return None

            return json.loads(entry.value)

        return await self._execute_with_session(_get)

    # ── Message History ──

    async def store_message(self, role: str, content: str, metadata: Optional[Dict] = None) -> None:
        """Store a conversation message."""
        async def _store(session: AsyncSession):
            # Delete oldest messages if over limit (100)
            count_stmt = select(ConversationHistory).where(
                ConversationHistory.session_id == self.session_id,
            )
            count_result = await session.execute(count_stmt)
            messages = count_result.scalars().all()

            if len(messages) >= 100:
                # Delete the oldest message
                oldest = messages[0]
                await session.delete(oldest)

            entry = ConversationHistory(
                session_id=self.session_id,
                role=role,
                content=content,
                metadata_json=metadata or {},
            )
            session.add(entry)

        await self._execute_with_session(_store, is_read=False)

    async def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get conversation history."""
        async def _get(session: AsyncSession):
            stmt = (
                select(ConversationHistory)
                .where(ConversationHistory.session_id == self.session_id)
                .order_by(desc(ConversationHistory.created_at))
                .limit(limit)
            )
            result = await session.execute(stmt)
            messages = result.scalars().all()

            # Return in chronological order
            return [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.created_at.isoformat(),
                    "metadata": msg.metadata_json,
                }
                for msg in reversed(messages)
            ]

        return await self._execute_with_session(_get)

    async def clear_history(self) -> None:
        """Clear conversation history."""
        async def _clear(session: AsyncSession):
            stmt = delete(ConversationHistory).where(
                ConversationHistory.session_id == self.session_id
            )
            await session.execute(stmt)

        await self._execute_with_session(_clear, is_read=False)

    # ── Page Context ──

    async def store_page_context(self, url: str, title: str, content: str) -> None:
        """Store current page context (30 min TTL)."""
        await self.store_context("page", {
            "url": url,
            "title": title,
            "content": content[:5000],  # Truncate long content
            "timestamp": datetime.utcnow().isoformat(),
        }, ttl=1800)

    async def get_page_context(self) -> Optional[Dict[str, Any]]:
        """Get current page context."""
        return await self.get_context("page")

    # ── Tool Results ──

    async def store_tool_result(self, tool_name: str, result: Any) -> None:
        """Store tool execution result (10 min TTL)."""
        await self.store_context(f"tool:{tool_name}", {
            "result": result,
            "timestamp": datetime.utcnow().isoformat(),
        }, ttl=600)

    # ── Session Summary ──

    async def get_session_summary(self) -> Dict[str, Any]:
        """Get a summary of the current session."""
        async def _get(session: AsyncSession):
            # Get message count
            count_stmt = select(ConversationHistory).where(
                ConversationHistory.session_id == self.session_id,
            )
            count_result = await session.execute(count_stmt)
            messages = count_result.scalars().all()
            message_count = len(messages)

            # Get page context
            page_ctx = await self.get_page_context()

            # Get the first and last message timestamps
            first_message = messages[0] if messages else None
            last_message = messages[-1] if messages else None

            return {
                "session_id": self.session_id,
                "message_count": message_count,
                "has_page_context": page_ctx is not None,
                "page_url": page_ctx.get("url") if page_ctx else None,
                "last_message": {
                    "role": last_message.role,
                    "content": last_message.content[:100],
                    "timestamp": last_message.created_at.isoformat(),
                } if last_message else None,
                "created_at": first_message.created_at.isoformat() if first_message else datetime.utcnow().isoformat(),
            }

        return await self._execute_with_session(_get)

    async def close(self) -> None:
        """Cleanup session data (optional)."""
        pass
