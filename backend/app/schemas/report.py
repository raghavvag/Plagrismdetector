from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid


class DetectionRequest(BaseModel):
    document_id: uuid.UUID


class MatchedSourceResponse(BaseModel):
    id: uuid.UUID
    source_id: uuid.UUID
    confidence_score: float
    match_type: str
    matched_sections: Dict[str, Any]
    
    class Config:
        from_attributes = True


class ReportResponse(BaseModel):
    id: uuid.UUID
    document_id: uuid.UUID
    overall_score: float
    verbatim_score: float
    semantic_score: float
    structural_score: float
    report_data: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True
