"""Research API routes for managing research projects."""
import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel

from app.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.research import ResearchProject, ResearchSource, ResearchFinding

router = APIRouter(prefix="/api/research", tags=["Research"])


class ResearchCreate(BaseModel):
    title: str
    query: str
    description: Optional[str] = None
    depth_level: int = 1


@router.post("/projects", status_code=201)
async def create_research_project(
    project_data: ResearchCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new research project."""
    project = ResearchProject(
        user_id=user.id,
        title=project_data.title,
        query=project_data.query,
        description=project_data.description,
        depth_level=project_data.depth_level,
        status="draft",
    )
    db.add(project)
    await db.flush()

    return {
        "id": str(project.id),
        "title": project.title,
        "query": project.query,
        "status": project.status,
        "created_at": project.created_at.isoformat(),
    }


@router.get("/projects")
async def list_research_projects(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List user research projects."""
    result = await db.execute(
        select(ResearchProject)
        .where(ResearchProject.user_id == user.id)
        .order_by(desc(ResearchProject.updated_at))
        .offset(offset)
        .limit(limit)
    )
    projects = result.scalars().all()

    return {
        "projects": [
            {
                "id": str(p.id),
                "title": p.title,
                "query": p.query[:100] + "..." if len(p.query) > 100 else p.query,
                "status": p.status,
                "source_count": len(p.sources) if hasattr(p, 'sources') else 0,
                "finding_count": len(p.findings) if hasattr(p, 'findings') else 0,
                "created_at": p.created_at.isoformat(),
                "updated_at": p.updated_at.isoformat(),
            }
            for p in projects
        ],
        "total": len(projects),
    }


@router.get("/projects/{project_id}")
async def get_research_project(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get research project details with sources and findings."""
    result = await db.execute(
        select(ResearchProject).where(
            ResearchProject.id == uuid.UUID(project_id),
            ResearchProject.user_id == user.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Research project not found")

    sources_result = await db.execute(
        select(ResearchSource).where(ResearchSource.project_id == project.id)
    )
    sources = sources_result.scalars().all()

    findings_result = await db.execute(
        select(ResearchFinding).where(ResearchFinding.project_id == project.id)
    )
    findings = findings_result.scalars().all()

    return {
        "id": str(project.id),
        "title": project.title,
        "query": project.query,
        "description": project.description,
        "status": project.status,
        "summary": project.summary,
        "sources": [
            {
                "id": str(s.id),
                "url": s.url,
                "title": s.title,
                "content_type": s.content_type,
                "relevance_score": s.relevance_score,
                "summary": s.summary,
            }
            for s in sources
        ],
        "findings": [
            {
                "id": str(f.id),
                "key_finding": f.key_finding,
                "context": f.context,
                "importance": f.importance,
                "tags": f.tags,
            }
            for f in findings
        ],
        "created_at": project.created_at.isoformat(),
        "updated_at": project.updated_at.isoformat(),
    }


@router.post("/projects/{project_id}/execute")
async def execute_research(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Execute a research project using the Research Agent."""
    result = await db.execute(
        select(ResearchProject).where(
            ResearchProject.id == uuid.UUID(project_id),
            ResearchProject.user_id == user.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Research project not found")

    project.status = "in_progress"
    await db.flush()

    # Research will be executed asynchronously
    return {
        "message": "Research started",
        "project_id": project_id,
        "status": "in_progress",
    }


@router.delete("/projects/{project_id}")
async def delete_research_project(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a research project."""
    result = await db.execute(
        select(ResearchProject).where(
            ResearchProject.id == uuid.UUID(project_id),
            ResearchProject.user_id == user.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Research project not found")

    await db.delete(project)
    return {"message": "Research project deleted"}
