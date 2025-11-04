from sqlalchemy.orm import Session
from typing import List, Dict, Any
import uuid
from datetime import datetime, timedelta

from app.models.progress import UserProgress, EducationalContent
from app.models.report import PlagiarismReport
from app.models.document import Document


class FeedbackService:
    """Educational feedback and progress tracking service"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def generate_personalized_feedback(self, user_id: uuid.UUID) -> Dict[str, Any]:
        """Generate personalized feedback for user"""
        # Get user's progress records
        progress_records = self.db.query(UserProgress).filter(
            UserProgress.user_id == user_id
        ).all()
        
        # Get user's recent reports
        recent_reports = self.db.query(PlagiarismReport).join(Document).filter(
            Document.user_id == user_id
        ).order_by(PlagiarismReport.created_at.desc()).limit(10).all()
        
        # Analyze performance
        analysis = self._analyze_performance(progress_records, recent_reports)
        
        # Generate feedback
        feedback = {
            "user_id": user_id,
            "overall_assessment": analysis["assessment"],
            "strengths": analysis["strengths"],
            "areas_for_improvement": analysis["weaknesses"],
            "recommendations": await self.get_recommendations(user_id),
            "progress_summary": analysis["summary"]
        }
        
        return feedback
    
    def _analyze_performance(
        self, 
        progress_records: List[UserProgress], 
        recent_reports: List[PlagiarismReport]
    ) -> Dict[str, Any]:
        """Analyze user's performance"""
        if not recent_reports:
            return {
                "assessment": "No submissions yet. Start by submitting your first document!",
                "strengths": [],
                "weaknesses": [],
                "summary": {"total_submissions": 0}
            }
        
        # Calculate metrics
        total_subs = len(recent_reports)
        avg_overall = sum(r.overall_score for r in recent_reports) / total_subs
        avg_verbatim = sum(r.verbatim_score for r in recent_reports) / total_subs
        avg_semantic = sum(r.semantic_score for r in recent_reports) / total_subs
        avg_structural = sum(r.structural_score for r in recent_reports) / total_subs
        
        # Check for improvement
        if len(recent_reports) >= 2:
            old_avg = sum(r.overall_score for r in recent_reports[5:]) / max(len(recent_reports[5:]), 1)
            new_avg = sum(r.overall_score for r in recent_reports[:5]) / min(5, len(recent_reports))
            improvement = old_avg - new_avg  # Lower score is better
        else:
            improvement = 0
        
        # Generate assessment
        if avg_overall < 20:
            assessment = "Excellent work! Your writing shows strong originality and proper citation practices."
        elif avg_overall < 40:
            assessment = "Good progress! You're developing solid academic writing skills."
        elif avg_overall < 60:
            assessment = "You're on the right track, but there's room for improvement in originality and citation."
        else:
            assessment = "Your submissions show significant similarity to other sources. Let's work on paraphrasing and proper attribution."
        
        # Identify strengths
        strengths = []
        if avg_verbatim < 30:
            strengths.append("Low verbatim copying - you're writing in your own words!")
        if avg_semantic < 40:
            strengths.append("Good paraphrasing skills - you effectively reword ideas")
        if improvement > 10:
            strengths.append(f"Improving rapidly - {improvement:.1f}% reduction in similarity!")
        
        # Identify weaknesses
        weaknesses = []
        if avg_verbatim > 50:
            weaknesses.append("High verbatim copying detected - try writing more in your own words")
        if avg_semantic > 60:
            weaknesses.append("Paraphrasing needs work - practice restating ideas differently")
        if avg_structural > 70:
            weaknesses.append("Document structure too similar to sources - reorganize your ideas")
        
        return {
            "assessment": assessment,
            "strengths": strengths if strengths else ["Keep practicing to build your strengths!"],
            "weaknesses": weaknesses if weaknesses else ["You're doing well across the board!"],
            "summary": {
                "total_submissions": total_subs,
                "average_score": round(avg_overall, 1),
                "improvement_trend": "improving" if improvement > 5 else "stable",
                "improvement_rate": round(improvement, 1)
            }
        }
    
    async def get_recommendations(self, user_id: uuid.UUID) -> List[Dict[str, Any]]:
        """Get personalized learning recommendations"""
        # Get user's recent reports
        recent_reports = self.db.query(PlagiarismReport).join(Document).filter(
            Document.user_id == user_id
        ).order_by(PlagiarismReport.created_at.desc()).limit(5).all()
        
        recommendations = []
        
        if not recent_reports:
            return [{
                "title": "Getting Started",
                "description": "Learn the basics of academic integrity and proper citation",
                "priority": "high",
                "content_type": "tutorial",
                "estimated_time": "15 minutes"
            }]
        
        avg_verbatim = sum(r.verbatim_score for r in recent_reports) / len(recent_reports)
        avg_semantic = sum(r.semantic_score for r in recent_reports) / len(recent_reports)
        
        # Personalized recommendations based on scores
        if avg_verbatim > 50:
            recommendations.append({
                "title": "Mastering Paraphrasing Techniques",
                "description": "Learn effective strategies to rewrite content in your own words",
                "priority": "high",
                "content_type": "tutorial",
                "estimated_time": "20 minutes"
            })
        
        if avg_semantic > 50:
            recommendations.append({
                "title": "Advanced Paraphrasing: Beyond Word Substitution",
                "description": "Learn to restructure ideas and arguments for true originality",
                "priority": "high",
                "content_type": "video",
                "estimated_time": "15 minutes"
            })
        
        if avg_verbatim > 30 or avg_semantic > 30:
            recommendations.append({
                "title": "Citation Styles and Proper Attribution",
                "description": "Master APA, MLA, and Chicago citation formats",
                "priority": "medium",
                "content_type": "tutorial",
                "estimated_time": "25 minutes"
            })
        
        # Always suggest practice
        recommendations.append({
            "title": "Interactive Paraphrasing Exercise",
            "description": "Practice your skills with real-world examples and get instant feedback",
            "priority": "medium",
            "content_type": "exercise",
            "estimated_time": "30 minutes"
        })
        
        return recommendations[:3]  # Return top 3
    
    async def update_progress(self, user_id: uuid.UUID, report: PlagiarismReport):
        """Update user's progress based on new report"""
        # Update paraphrasing skill
        paraphrase_progress = self.db.query(UserProgress).filter(
            UserProgress.user_id == user_id,
            UserProgress.skill_type == "paraphrasing"
        ).first()
        
        if not paraphrase_progress:
            paraphrase_progress = UserProgress(
                user_id=user_id,
                skill_type="paraphrasing",
                skill_level=max(0, 100 - report.semantic_score),
                submissions_count=1,
                last_score=report.semantic_score
            )
            self.db.add(paraphrase_progress)
        else:
            # Calculate improvement
            if paraphrase_progress.last_score:
                improvement = paraphrase_progress.last_score - report.semantic_score
                paraphrase_progress.improvement_rate = improvement
            
            paraphrase_progress.submissions_count += 1
            paraphrase_progress.skill_level = max(0, 100 - report.semantic_score)
            paraphrase_progress.last_score = report.semantic_score
        
        # Update citation skill
        citation_progress = self.db.query(UserProgress).filter(
            UserProgress.user_id == user_id,
            UserProgress.skill_type == "citation"
        ).first()
        
        if not citation_progress:
            citation_progress = UserProgress(
                user_id=user_id,
                skill_type="citation",
                skill_level=max(0, 100 - report.verbatim_score),
                submissions_count=1,
                last_score=report.verbatim_score
            )
            self.db.add(citation_progress)
        else:
            if citation_progress.last_score:
                improvement = citation_progress.last_score - report.verbatim_score
                citation_progress.improvement_rate = improvement
            
            citation_progress.submissions_count += 1
            citation_progress.skill_level = max(0, 100 - report.verbatim_score)
            citation_progress.last_score = report.verbatim_score
        
        self.db.commit()
