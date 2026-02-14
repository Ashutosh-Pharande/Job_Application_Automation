"""
COMPLETE Job Model - WITH JobMatch Relationship
File: backend/app/models/job.py
"""

from sqlalchemy import Column, Integer, String, DateTime, JSON, Text, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Track which resume triggered this job scrape
    resume_id = Column(Integer, ForeignKey('resumes.id'), nullable=True, index=True)
    
    # Job details
    title = Column(String, nullable=False, index=True)
    company = Column(String, nullable=False, index=True)
    location = Column(String, nullable=True)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    work_type = Column(String, nullable=True)  # remote, onsite, hybrid
    
    # Job description
    description = Column(Text, nullable=True)
    requirements = Column(Text, nullable=True)
    
    # Extracted data
    skills_required = Column(JSON, nullable=True)  # List of required skills
    experience_required = Column(String, nullable=True)  # e.g., "2-5 years"
    
    # Source information
    job_url = Column(String, nullable=True)
    source_platform = Column(String, nullable=True)  # e.g., "LinkedIn", "Indeed"
    external_job_id = Column(String, nullable=True)  # ID from source platform
    
    # Metadata
    posted_date = Column(DateTime(timezone=True), nullable=True)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    resume = relationship("Resume", back_populates="jobs")
    applications = relationship("Application", back_populates="job")
    matches = relationship("JobMatch", back_populates="job", cascade="all, delete-orphan")  # ← NEW
    
    def to_dict(self):
        """Convert Job object to dictionary for API responses"""
        return {
            "id": self.id,
            "resume_id": self.resume_id,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "salary_min": self.salary_min,
            "salary_max": self.salary_max,
            "work_type": self.work_type,
            "description": self.description,
            "requirements": self.requirements,
            "skills_required": self.skills_required,
            "experience_required": self.experience_required,
            "job_url": self.job_url,
            "source_platform": self.source_platform,
            "external_job_id": self.external_job_id,
            "posted_date": self.posted_date.isoformat() if self.posted_date else None,
            "scraped_at": self.scraped_at.isoformat() if self.scraped_at else None,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }