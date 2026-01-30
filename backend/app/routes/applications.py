from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Application, Job, Resume
from typing import Optional
from datetime import datetime

router = APIRouter()

@router.get("/")
def get_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get all applications with optional status filter
    """
    # TODO: Filter by authenticated user_id
    user_id = 1  # Dummy user for now
    
    query = db.query(Application).filter(Application.user_id == user_id)
    
    # Apply status filter
    if status:
        query = query.filter(Application.status == status)
    
    # Paginate
    applications = query.offset(skip).limit(limit).all()
    
    return {
        "total": query.count(),
        "applications": [
            {
                "id": app.id,
                "job_id": app.job_id,
                "job_title": app.job.title if app.job else None,
                "company": app.job.company if app.job else None,
                "status": app.status,
                "match_score": app.match_score,
                "applied_date": app.applied_date,
                "last_update_date": app.last_update_date,
                "interview_date": app.interview_date,
                "notes": app.notes
            }
            for app in applications
        ]
    }

@router.get("/{application_id}")
def get_application_by_id(application_id: int, db: Session = Depends(get_db)):
    """
    Get a specific application by ID
    """
    application = db.query(Application).filter(Application.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    return {
        "id": application.id,
        "job_id": application.job_id,
        "job_title": application.job.title if application.job else None,
        "company": application.job.company if application.job else None,
        "status": application.status,
        "match_score": application.match_score,
        "cover_letter": application.cover_letter,
        "applied_date": application.applied_date,
        "last_update_date": application.last_update_date,
        "interview_date": application.interview_date,
        "notes": application.notes,
        "company_response": application.company_response
    }

@router.post("/apply")
def apply_to_job(
    job_id: int,
    resume_id: int,
    db: Session = Depends(get_db)
):
    """
    Apply to a job (creates application record)
    """
    # TODO: Get authenticated user_id
    user_id = 1  # Dummy user for now
    
    # Verify job exists
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Verify resume exists
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    # Check if already applied
    existing_app = db.query(Application).filter(
        Application.job_id == job_id,
        Application.user_id == user_id
    ).first()
    
    if existing_app:
        raise HTTPException(status_code=400, detail="Already applied to this job")
    
    # Create application
    application = Application(
        user_id=user_id,
        resume_id=resume_id,
        job_id=job_id,
        status="applied",
        match_score=85  # TODO: Calculate using Job Matcher Agent
    )
    
    db.add(application)
    db.commit()
    db.refresh(application)
    
    return {
        "message": "Application submitted successfully",
        "application_id": application.id,
        "job_title": job.title,
        "company": job.company,
        "status": application.status
    }

@router.patch("/{application_id}/status")
def update_application_status(
    application_id: int,
    status: str,
    notes: Optional[str] = None,
    interview_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """
    Update application status
    """
    application = db.query(Application).filter(Application.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # Update status
    application.status = status
    if notes:
        application.notes = notes
    if interview_date:
        application.interview_date = interview_date
    
    db.commit()
    db.refresh(application)
    
    return {
        "message": "Application status updated",
        "application_id": application.id,
        "status": application.status
    }