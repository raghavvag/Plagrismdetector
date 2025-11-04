from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
import uuid

from app.core.database import get_db
from app.models.document import Document
from app.models.report import PlagiarismReport
from app.schemas.report import ReportResponse, DetectionRequest
from app.services.detection_service import DetectionService
from app.api.v1.endpoints.auth import oauth2_scheme
from app.api.v1.endpoints.documents import get_current_user_id

router = APIRouter()


@router.post("/analyze/{document_id}", response_model=ReportResponse)
async def analyze_document(
    document_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    user_id: uuid.UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Analyze document for plagiarism"""
    # Verify document ownership
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Check if already analyzed
    existing_report = db.query(PlagiarismReport).filter(
        PlagiarismReport.document_id == document_id
    ).first()
    
    if existing_report:
        return existing_report
    
    # Run detection
    detection_service = DetectionService(db)
    
    try:
        report = await detection_service.analyze_document(document)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/report/{document_id}", response_model=ReportResponse)
async def get_report(
    document_id: uuid.UUID,
    user_id: uuid.UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get plagiarism report for a document"""
    # Verify document ownership
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    report = db.query(PlagiarismReport).filter(
        PlagiarismReport.document_id == document_id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found. Please analyze the document first.")
    
    return report


@router.get("/report/{document_id}/details")
async def get_report_details(
    document_id: uuid.UUID,
    user_id: uuid.UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get detailed plagiarism report with explanations"""
    report = db.query(PlagiarismReport).filter(
        PlagiarismReport.document_id == document_id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Verify ownership
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "report": report,
        "document": document,
        "detailed_data": report.report_data,
        "matched_sources": report.matched_sources
    }
