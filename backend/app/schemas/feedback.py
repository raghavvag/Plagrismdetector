from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uuid


class ProgressResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    skill_type: str
    skill_level: float
    submissions_count: int
    improvement_rate: float
    updated_at: datetime
    
    class Config:
        from_attributes = True


class FeedbackResponse(BaseModel):
    user_id: uuid.UUID
    overall_assessment: str
    strengths: List[str]
    areas_for_improvement: List[str]
    recommendations: List[dict]
    progress_summary: dict
