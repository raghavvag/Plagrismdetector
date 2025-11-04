from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.core.database import get_db
from app.models.progress import UserProgress, EducationalContent
from app.schemas.feedback import ProgressResponse, FeedbackResponse
from app.services.feedback_service import FeedbackService
from app.api.v1.endpoints.documents import get_current_user_id

router = APIRouter()


@router.get("/progress", response_model=List[ProgressResponse])
async def get_user_progress(
    user_id: uuid.UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get user's learning progress"""
    progress_records = db.query(UserProgress).filter(
        UserProgress.user_id == user_id
    ).all()
    
    return progress_records


@router.get("/personalized", response_model=FeedbackResponse)
async def get_personalized_feedback(
    user_id: uuid.UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get personalized educational feedback"""
    feedback_service = FeedbackService(db)
    
    try:
        feedback = await feedback_service.generate_personalized_feedback(user_id)
        return feedback
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate feedback: {str(e)}")


@router.get("/recommendations")
async def get_learning_recommendations(
    user_id: uuid.UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get learning content recommendations"""
    feedback_service = FeedbackService(db)
    
    try:
        recommendations = await feedback_service.get_recommendations(user_id)
        return {"recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")


@router.get("/tutorials")
async def list_tutorials(db: Session = Depends(get_db)):
    """List available educational tutorials"""
    tutorials = db.query(EducationalContent).filter(
        EducationalContent.content_type == "tutorial"
    ).all()
    
    return {"tutorials": tutorials}
