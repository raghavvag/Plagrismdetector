from fastapi import APIRouter
from app.api.v1.endpoints import auth, documents, detection, rewriting, feedback

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])
api_router.include_router(detection.router, prefix="/detection", tags=["Detection"])
api_router.include_router(rewriting.router, prefix="/rewriting", tags=["Rewriting"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])
