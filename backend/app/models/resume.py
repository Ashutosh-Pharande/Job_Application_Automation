"""
COMPLETE Resume Model - WITH JobMatch Relationship
File: backend/app/models/resume.py
"""

from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Resume(Base):
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # File information
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    
    # Parsed resume data (stored as JSON)
    parsed_data = Column(JSON, nullable=True)
    
    # Extracted fields
    skills = Column(JSON, nullable=True)  # List of skills
    experience = Column(JSON, nullable=True)  # List of experience objects
    education = Column(JSON, nullable=True)  # List of education objects
    projects = Column(JSON, nullable=True)  # List of projects
    
    # User preferences
    desired_role = Column(String, nullable=True)
    preferred_location = Column(String, nullable=True)
    min_salary = Column(Integer, nullable=True)
    max_salary = Column(Integer, nullable=True)
    work_type = Column(String, nullable=True)  # remote, onsite, hybrid
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="resumes")
    applications = relationship("Application", back_populates="resume")
    jobs = relationship("Job", back_populates="resume")
    matches = relationship("JobMatch", back_populates="resume", cascade="all, delete-orphan")  # ← NEW