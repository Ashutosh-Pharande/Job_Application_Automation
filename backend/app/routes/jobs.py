from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Job
from typing import Optional, List

router = APIRouter()

@router.get("/")
def get_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    work_type: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get all jobs with optional filters
    """
    query = db.query(Job).filter(Job.is_active == True)
    
    # Apply filters
    if work_type:
        query = query.filter(Job.work_type == work_type.lower())
    
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))
    
    # Paginate
    jobs = query.offset(skip).limit(limit).all()
    
    return {
        "total": query.count(),
        "jobs": [
            {
                "id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "salary_min": job.salary_min,
                "salary_max": job.salary_max,
                "work_type": job.work_type,
                "description": job.description,
                "skills_required": job.skills_required,
                "job_url": job.job_url,
                "posted_date": job.posted_date,
                "created_at": job.created_at
            }
            for job in jobs
        ]
    }

@router.get("/{job_id}")
def get_job_by_id(job_id: int, db: Session = Depends(get_db)):
    """
    Get a specific job by ID
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "salary_min": job.salary_min,
        "salary_max": job.salary_max,
        "work_type": job.work_type,
        "description": job.description,
        "requirements": job.requirements,
        "skills_required": job.skills_required,
        "experience_required": job.experience_required,
        "job_url": job.job_url,
        "source_platform": job.source_platform,
        "posted_date": job.posted_date,
        "created_at": job.created_at
    }

@router.post("/")
def create_job(
    title: str,
    company: str,
    location: Optional[str] = None,
    salary_min: Optional[int] = None,
    salary_max: Optional[int] = None,
    work_type: Optional[str] = None,
    description: Optional[str] = None,
    requirements: Optional[str] = None,
    job_url: Optional[str] = None,
    source_platform: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Create a new job listing (used by Job Scraper Agent)
    """
    job = Job(
        title=title,
        company=company,
        location=location,
        salary_min=salary_min,
        salary_max=salary_max,
        work_type=work_type,
        description=description,
        requirements=requirements,
        job_url=job_url,
        source_platform=source_platform
    )
    
    db.add(job)
    db.commit()
    db.refresh(job)
    
    return {
        "message": "Job created successfully",
        "job_id": job.id,
        "title": job.title,
        "company": job.company
    }