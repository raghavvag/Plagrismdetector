from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Database - Using SQLite for simplicity (no Docker needed)
    DATABASE_URL: str = "sqlite:///./plagiarism.db"
    
    # File storage - Local filesystem (no MinIO needed)
    UPLOAD_DIR: str = "./data/uploads"
    
    # JWT
    SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI Models
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    REWRITING_MODEL: str = "t5-base"
    SPACY_MODEL: str = "en_core_web_sm"
    
    # Vector Database
    USE_CHROMA: bool = True  # Use ChromaDB for local development
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    
    # Pinecone (optional)
    PINECONE_API_KEY: str = ""
    PINECONE_ENVIRONMENT: str = ""
    
    # App Settings
    DEBUG: bool = True
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".docx", ".txt", ".doc"]
    
    # Detection Thresholds
    VERBATIM_THRESHOLD: float = 0.85
    SEMANTIC_THRESHOLD: float = 0.75
    STRUCTURAL_THRESHOLD: float = 0.70
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
