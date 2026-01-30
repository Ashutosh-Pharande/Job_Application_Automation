from sqlalchemy import Column, Integer, String, DateTime, JSON, Text, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    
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
    applications = relationship("Application", back_populates="job")