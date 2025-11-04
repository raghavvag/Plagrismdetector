from pydantic import BaseModel
from typing import Optional, List


class RewriteRequest(BaseModel):
    text: str
    context: Optional[str] = None
    num_alternatives: Optional[int] = 3


class RewriteSuggestion(BaseModel):
    text: str
    explanation: str
    confidence: float


class RewriteResponse(BaseModel):
    original_text: str
    suggestions: List[dict]
    explanations: List[str]
