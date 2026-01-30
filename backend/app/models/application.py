from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Application(Base):
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    
    # Application details
    status = Column(String, default="applied")  # applied, in_review, interview_scheduled, rejected, accepted
    
    # AI-generated content
    cover_letter = Column(Text, nullable=True)
    tailored_resume_data = Column(JSON, nullable=True)
    
    # Match score
    match_score = Column(Integer, nullable=True)  # 0-100 score from Job Matcher Agent
    
    # Application tracking
    applied_date = Column(DateTime(timezone=True), server_default=func.now())
    last_update_date = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Notes and responses
    notes = Column(Text, nullable=True)
    company_response = Column(Text, nullable=True)
    interview_date = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="applications")
    resume = relationship("Resume", back_populates="applications")
    job = relationship("Job", back_populates="applications")