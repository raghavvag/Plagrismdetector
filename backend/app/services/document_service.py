from fastapi import UploadFile
from sqlalchemy.orm import Session
import os
import uuid
from pathlib import Path
import PyPDF2
import docx

from app.models.document import Document
from app.core.config import settings


class DocumentService:
    """Service for document management"""
    
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = Path("data/uploads")
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    async def upload_document(self, file: UploadFile, user_id: uuid.UUID) -> Document:
        """Upload and process a document"""
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in settings.ALLOWED_EXTENSIONS:
            raise ValueError(f"File type {file_ext} not supported")
        
        # Generate unique filename
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = self.upload_dir / unique_filename
        
        # Save file
        content = await file.read()
        
        # Check file size
        if len(content) > settings.MAX_UPLOAD_SIZE:
            raise ValueError("File size exceeds maximum allowed")
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Extract text
        text_content = self._extract_text(file_path, file_ext)
        
        # Create document record
        document = Document(
            user_id=user_id,
            filename=file.filename,
            file_path=str(file_path),
            file_type=file_ext,
            file_size=len(content),
            text_content=text_content,
            processed=False
        )
        
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        
        return document
    
    def _extract_text(self, file_path: Path, file_ext: str) -> str:
        """Extract text from document"""
        try:
            if file_ext == ".pdf":
                return self._extract_from_pdf(file_path)
            elif file_ext in [".docx", ".doc"]:
                return self._extract_from_docx(file_path)
            elif file_ext == ".txt":
                return self._extract_from_txt(file_path)
            else:
                return ""
        except Exception as e:
            print(f"Text extraction failed: {e}")
            return ""
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF"""
        text = ""
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text.strip()
    
    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX"""
        doc = docx.Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text.strip()
    
    def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT"""
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().strip()
