"""Notes API routes."""
import uuid
from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel

from app.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.note import Note, NoteTag

router = APIRouter(prefix="/api/notes", tags=["Notes"])


class NoteCreate(BaseModel):
    title: str
    content: str
    source_url: Optional[str] = None
    source_title: Optional[str] = None
    tags: List[str] = []


class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    is_pinned: Optional[bool] = None
    is_archived: Optional[bool] = None
    tags: Optional[List[str]] = None


@router.get("")
async def list_notes(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    tag: Optional[str] = Query(None),
    archived: bool = Query(False),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List user notes."""
    query = select(Note).where(Note.user_id == user.id, Note.is_archived == archived)

    if tag:
        query = query.where(Note.tags.any(tag))

    query = query.order_by(desc(Note.is_pinned), desc(Note.updated_at)).offset(offset).limit(limit)
    result = await db.execute(query)
    notes = result.scalars().all()

    return {
        "notes": [
            {
                "id": str(n.id),
                "title": n.title,
                "content": n.content,
                "source_url": n.source_url,
                "source_title": n.source_title,
                "is_pinned": n.is_pinned,
                "is_archived": n.is_archived,
                "tags": n.tags,
                "created_at": n.created_at.isoformat(),
                "updated_at": n.updated_at.isoformat(),
            }
            for n in notes
        ],
        "total": len(notes),
    }


@router.post("", status_code=201)
async def create_note(
    note_data: NoteCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new note."""
    note = Note(
        user_id=user.id,
        title=note_data.title,
        content=note_data.content,
        source_url=note_data.source_url,
        source_title=note_data.source_title,
        tags=note_data.tags,
    )
    db.add(note)
    await db.flush()

    return {
        "id": str(note.id),
        "title": note.title,
        "content": note.content[:200] + "..." if len(note.content) > 200 else note.content,
        "tags": note.tags,
        "created_at": note.created_at.isoformat(),
    }


@router.get("/{note_id}")
async def get_note(
    note_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific note."""
    result = await db.execute(
        select(Note).where(Note.id == uuid.UUID(note_id), Note.user_id == user.id)
    )
    note = result.scalar_one_or_none()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    return {
        "id": str(note.id),
        "title": note.title,
        "content": note.content,
        "source_url": note.source_url,
        "source_title": note.source_title,
        "is_pinned": note.is_pinned,
        "tags": note.tags,
        "created_at": note.created_at.isoformat(),
        "updated_at": note.updated_at.isoformat(),
    }


@router.put("/{note_id}")
async def update_note(
    note_id: str,
    note_data: NoteUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a note."""
    result = await db.execute(
        select(Note).where(Note.id == uuid.UUID(note_id), Note.user_id == user.id)
    )
    note = result.scalar_one_or_none()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    if note_data.title is not None:
        note.title = note_data.title
    if note_data.content is not None:
        note.content = note_data.content
    if note_data.is_pinned is not None:
        note.is_pinned = note_data.is_pinned
    if note_data.is_archived is not None:
        note.is_archived = note_data.is_archived
    if note_data.tags is not None:
        note.tags = note_data.tags
    note.updated_at = datetime.utcnow()

    return {"message": "Note updated", "id": note_id}


@router.delete("/{note_id}")
async def delete_note(
    note_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a note."""
    result = await db.execute(
        select(Note).where(Note.id == uuid.UUID(note_id), Note.user_id == user.id)
    )
    note = result.scalar_one_or_none()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    await db.delete(note)
    return {"message": "Note deleted"}
