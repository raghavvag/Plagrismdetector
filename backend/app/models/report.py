from sqlalchemy import Column, String, DateTime, Float, Integer, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

from app.core.database import Base


class PlagiarismReport(Base):
    __tablename__ = "plagiarism_reports"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False, unique=True)
    
    # Overall scores (0-100)
    overall_score = Column(Float, nullable=False)
    verbatim_score = Column(Float, default=0.0)
    semantic_score = Column(Float, default=0.0)
    structural_score = Column(Float, default=0.0)
    
    # Detailed report data (JSON)
    report_data = Column(JSON)  # Contains matches, explanations, highlights, etc.
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    document = relationship("Document", back_populates="report")
    matched_sources = relationship("MatchedSource", back_populates="report", cascade="all, delete-orphan")


class Source(Base):
    __tablename__ = "sources"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    authors = Column(String)
    url = Column(String)
    content = Column(String)  # Source text content
    publication_date = Column(DateTime)
    source_type = Column(String)  # 'web', 'academic', 'database'
    indexed_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    matches = relationship("MatchedSource", back_populates="source")


class MatchedSource(Base):
    __tablename__ = "matched_sources"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id = Column(UUID(as_uuid=True), ForeignKey("plagiarism_reports.id"), nullable=False)
    source_id = Column(UUID(as_uuid=True), ForeignKey("sources.id"), nullable=False)
    
    confidence_score = Column(Float, nullable=False)  # 0-1
    match_type = Column(String)  # 'verbatim', 'semantic', 'structural'
    matched_sections = Column(JSON)  # Details about matched sections
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    report = relationship("PlagiarismReport", back_populates="matched_sources")
    source = relationship("Source", back_populates="matches")
