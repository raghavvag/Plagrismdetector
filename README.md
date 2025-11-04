# AI-Based Plagiarism Detection Tool
## Educational AI for Academic Integrity

A comprehensive plagiarism detection system that transforms checking from punitive to educational.

## Features
- Multi-level detection (verbatim, semantic, structural)
- Explainable AI with clear feedback
- Source attribution and citation generation
- Intelligent rewriting suggestions
- Educational feedback and progress tracking

## Quick Start

### Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

### Docker Setup
```bash
docker-compose up -d
```

## Architecture
- **Backend**: FastAPI + Python 3.11
- **Frontend**: React + TypeScript
- **Database**: PostgreSQL + Redis
- **AI/ML**: Sentence Transformers, spaCy, HuggingFace Transformers
- **Vector DB**: Pinecone (for semantic search)

## Project Structure
See IMPLEMENTATION_PLAN.md for complete architectural details.
