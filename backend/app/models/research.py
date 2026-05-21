"""Research models for managing research projects and findings."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, Float, JSON, Integer
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship

from app.database import Base


class ResearchProject(Base):
    __tablename__ = "research_projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    query = Column(Text, nullable=False)
    status = Column(String(20), default="draft")  # draft, in_progress, completed, failed
    depth_level = Column(Integer, default=1)
    summary = Column(Text, nullable=True)
    meta_data = Column(JSON, default=dict)  # renamed from 'metadata' (reserved in DeclarativeBase)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="research_projects")
    sources = relationship("ResearchSource", back_populates="project", cascade="all, delete-orphan")
    findings = relationship("ResearchFinding", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<ResearchProject {self.title}>"


class ResearchSource(Base):
    __tablename__ = "research_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False)
    url = Column(String(2048), nullable=False)
    title = Column(String(500), nullable=True)
    content_type = Column(String(50), nullable=True)  # article, video, pdf, documentation, github
    relevance_score = Column(Float, default=0.0)
    summary = Column(Text, nullable=True)
    raw_content = Column(Text, nullable=True)
    meta_data = Column(JSON, default=dict)  # renamed from 'metadata' (reserved in DeclarativeBase)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("ResearchProject", back_populates="sources")

    def __repr__(self):
        return f"<ResearchSource {self.title}>"


class ResearchFinding(Base):
    __tablename__ = "research_findings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False)
    source_id = Column(UUID(as_uuid=True), ForeignKey("research_sources.id", ondelete="SET NULL"), nullable=True)
    key_finding = Column(Text, nullable=False)
    context = Column(Text, nullable=True)
    importance = Column(String(20), default="medium")  # high, medium, low
    tags = Column(ARRAY(String(50)), default=[])
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("ResearchProject", back_populates="findings")
    source = relationship("ResearchSource")

    def __repr__(self):
        return f"<ResearchFinding {self.key_finding[:50]}>"


