# AI-Based Plagiarism Detection Tool - Quick Start Guide

## Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL, Redis, MinIO (via Docker)

## Backend Setup

1. **Start Docker services:**
```powershell
docker-compose up -d
```

2. **Setup backend:**
```powershell
cd backend
.\setup.ps1
```

3. **Initialize database:**
```powershell
python init_db.py
```

4. **Run the backend server:**
```powershell
uvicorn app.main:app --reload
```

Backend will be available at: http://localhost:8000
API Docs at: http://localhost:8000/api/docs

## Frontend Setup

1. **Setup frontend:**
```powershell
cd frontend
.\setup.ps1
```

2. **Start development server:**
```powershell
npm start
```

Frontend will be available at: http://localhost:3000

## Default Credentials
- Email: admin@plagiarism.ai
- Password: admin123

## Project Structure

```
aiproject/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── core/        # Config & database
│   │   ├── models/      # Database models
│   │   ├── schemas/     # Pydantic schemas
│   │   └── services/    # Business logic
│   ├── data/            # Uploaded files & vector DB
│   └── requirements.txt
│
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── context/     # Auth context
│   │   └── pages/       # Page components
│   └── package.json
│
└── docker-compose.yml   # PostgreSQL, Redis, MinIO
```

## Features Implemented

### Core Features ✅
- Multi-level plagiarism detection (verbatim, semantic, structural)
- Explainable AI with clear feedback
- AI-powered rewriting suggestions
- Progress tracking and personalized feedback
- User authentication and authorization

### API Endpoints
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/documents/upload` - Upload document
- `POST /api/v1/detection/analyze/{id}` - Analyze document
- `GET /api/v1/detection/report/{id}` - Get report
- `POST /api/v1/rewriting/suggest` - Get rewrite suggestions
- `GET /api/v1/feedback/progress` - Get user progress
- `GET /api/v1/feedback/personalized` - Get personalized feedback

## Technology Stack

**Backend:**
- FastAPI - Modern Python web framework
- SQLAlchemy - ORM
- PostgreSQL - Main database
- Redis - Caching
- Sentence Transformers - Semantic analysis
- spaCy - NLP processing
- T5 - Text rewriting
- ChromaDB - Vector database

**Frontend:**
- React 18 - UI framework
- TypeScript - Type safety
- TailwindCSS - Styling
- Axios - HTTP client
- Recharts - Data visualization

## Next Steps

1. Add more sample sources to database for testing
2. Fine-tune detection thresholds
3. Implement web crawling for source attribution
4. Add more educational content
5. Implement citation generation

## Troubleshooting

**Backend won't start:**
- Ensure Docker containers are running: `docker ps`
- Check database connection in `.env`

**Models not loading:**
- Download spaCy model: `python -m spacy download en_core_web_sm`
- Models will auto-download on first use (requires internet)

**Frontend errors:**
- Delete `node_modules` and run `npm install` again
- Clear browser cache

## Support

For issues or questions, refer to:
- API Documentation: http://localhost:8000/api/docs
- IMPLEMENTATION_PLAN.md for architectural details
