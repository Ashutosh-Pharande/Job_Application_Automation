"""
JobMatch Model - Stores match results for job-resume pairs
File: backend/app/models/job_match.py

This model stores the matching scores between jobs and resumes.
"""

from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class JobMatch(Base):
    __tablename__ = "job_matches"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Overall Match Score (0-100)
    match_score = Column(Float, nullable=False, index=True)
    
    # Individual Component Scores (0-100)
    skills_score = Column(Float, nullable=True)
    experience_score = Column(Float, nullable=True)
    location_score = Column(Float, nullable=True)
    salary_score = Column(Float, nullable=True)
    work_type_score = Column(Float, nullable=True)
    
    # Match Category for quick filtering
    match_category = Column(String(20), nullable=True, index=True)  # 'high', 'medium', 'low'
    
    # Timestamps
    matched_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    job = relationship("Job", back_populates="matches")
    resume = relationship("Resume", back_populates="matches")
    
    # Unique constraint: One match per job-resume pair
    __table_args__ = (
        UniqueConstraint('job_id', 'resume_id', name='uq_job_resume_match'),
    )
    
    def to_dict(self):
        """Convert JobMatch object to dictionary"""
        return {
            "id": self.id,
            "job_id": self.job_id,
            "resume_id": self.resume_id,
            "match_score": round(self.match_score, 2),
            "match_breakdown": {
                "skills": round(self.skills_score, 2) if self.skills_score else None,
                "experience": round(self.experience_score, 2) if self.experience_score else None,
                "location": round(self.location_score, 2) if self.location_score else None,
                "salary": round(self.salary_score, 2) if self.salary_score else None,
                "work_type": round(self.work_type_score, 2) if self.work_type_score else None
            },
            "match_category": self.match_category,
            "matched_at": self.matched_at.isoformat() if self.matched_at else None
        }
    
    @staticmethod
    def get_match_category(score: float) -> str:
        """
        Determine match category based on score
        
        Args:
            score: Match score (0-100)
            
        Returns:
            'high', 'medium', or 'low'
        """
        if score >= 80:
            return 'high'
        elif score >= 60:
            return 'medium'
        else:
            return 'low'