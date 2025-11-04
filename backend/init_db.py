"""
Database initialization script

Run this to create all tables
"""
from app.core.database import Base, engine
from app.models.user import User
from app.models.document import Document
from app.models.report import PlagiarismReport, Source, MatchedSource
from app.models.progress import UserProgress, EducationalContent


def init_db():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


def seed_data():
    """Seed initial data"""
    from app.core.database import SessionLocal
    from app.core.security import get_password_hash
    from app.models.user import UserRole
    
    db = SessionLocal()
    
    try:
        # Check if admin exists
        admin = db.query(User).filter(User.email == "admin@plagiarism.ai").first()
        if not admin:
            admin = User(
                email="admin@plagiarism.ai",
                hashed_password=get_password_hash("admin123"),
                full_name="Admin User",
                role=UserRole.ADMIN
            )
            db.add(admin)
            print("✓ Created admin user")
        
        # Add some sample sources for testing
        sample_source = db.query(Source).filter(Source.title == "Sample Academic Paper").first()
        if not sample_source:
            sample_source = Source(
                title="Sample Academic Paper",
                authors="John Doe",
                url="https://example.com/paper",
                content="Plagiarism is a serious academic offense. It involves using someone else's work without proper attribution. Students must learn to cite sources correctly and write in their own words.",
                source_type="academic"
            )
            db.add(sample_source)
            print("✓ Added sample source")
        
        # Add educational content
        tutorial = db.query(EducationalContent).filter(
            EducationalContent.title == "Introduction to Academic Integrity"
        ).first()
        
        if not tutorial:
            tutorial = EducationalContent(
                title="Introduction to Academic Integrity",
                content_type="tutorial",
                difficulty_level="beginner",
                topics="plagiarism,citation,paraphrasing",
                content="""
# Introduction to Academic Integrity

## What is Plagiarism?
Plagiarism is presenting someone else's work, ideas, or words as your own without proper attribution.

## Types of Plagiarism:
1. **Direct Plagiarism**: Copying text word-for-word without quotes or citation
2. **Paraphrasing Plagiarism**: Rephrasing someone's ideas without citation
3. **Mosaic Plagiarism**: Mixing copied phrases with your own without citation
4. **Self-Plagiarism**: Reusing your own previous work without disclosure

## How to Avoid Plagiarism:
- Always cite your sources
- Use quotation marks for direct quotes
- Paraphrase properly by truly restating in your own words
- Keep track of your sources while researching

## Proper Paraphrasing:
- Read and understand the original text
- Put it away and write from memory
- Use different sentence structure and vocabulary
- Always cite the original source
                """
            )
            db.add(tutorial)
            print("✓ Added educational content")
        
        db.commit()
        print("\n✅ Database seeded successfully!")
        print("\nDefault credentials:")
        print("  Email: admin@plagiarism.ai")
        print("  Password: admin123")
        
    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    seed_data()
