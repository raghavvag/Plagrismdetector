from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.core.database import get_db
from app.schemas.rewriting import RewriteRequest, RewriteResponse
from app.services.rewriting_service import RewritingService
from app.api.v1.endpoints.documents import get_current_user_id

router = APIRouter()


@router.post("/suggest", response_model=RewriteResponse)
async def get_rewriting_suggestions(
    request: RewriteRequest,
    user_id: uuid.UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get AI-powered rewriting suggestions for text"""
    rewriting_service = RewritingService()
    
    try:
        suggestions = await rewriting_service.generate_suggestions(
            text=request.text,
            context=request.context,
            num_alternatives=request.num_alternatives or 3
        )
        
        return {
            "original_text": request.text,
            "suggestions": suggestions,
            "explanations": [s.get("explanation", "") for s in suggestions]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rewriting failed: {str(e)}")


@router.post("/paraphrase")
async def paraphrase_text(
    request: RewriteRequest,
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    """Paraphrase text with educational tips"""
    rewriting_service = RewritingService()
    
    try:
        result = await rewriting_service.paraphrase_with_tips(request.text, request.context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Paraphrasing failed: {str(e)}")
