from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class DocumentResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    filename: str
    file_type: str
    file_size: Optional[int]
    processed: bool
    uploaded_at: datetime
    
    class Config:
        from_attributes = True


class DocumentList(BaseModel):
    documents: list[DocumentResponse]
    total: int
