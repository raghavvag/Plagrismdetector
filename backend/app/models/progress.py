from sqlalchemy import Column, String, DateTime, Float, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

from app.core.database import Base


class UserProgress(Base):
    __tablename__ = "user_progress"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Skill tracking
    skill_type = Column(String, nullable=False)  # 'paraphrasing', 'citation', 'writing'
    skill_level = Column(Float, default=0.0)  # 0-100
    
    # Metrics
    submissions_count = Column(Integer, default=0)
    improvement_rate = Column(Float, default=0.0)  # Percentage improvement
    
    # Historical data
    last_score = Column(Float)
    best_score = Column(Float)
    average_score = Column(Float)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="progress")


class EducationalContent(Base):
    __tablename__ = "educational_content"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    content_type = Column(String, nullable=False)  # 'tutorial', 'video', 'exercise'
    difficulty_level = Column(String)  # 'beginner', 'intermediate', 'advanced'
    topics = Column(String)  # Comma-separated
    content = Column(String)  # Text content or URL
    
    created_at = Column(DateTime, default=datetime.utcnow)
