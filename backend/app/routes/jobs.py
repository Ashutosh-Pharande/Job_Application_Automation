"""
COMPLETE Jobs Routes - WITH JOB MATCHER AGENT INTEGRATED
backend/app/routes/jobs.py

This file includes:
- All existing endpoints (job CRUD, scraping, stats)
- NEW: Job Matcher endpoints for intelligent job ranking
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
import os

from app.database import get_db
from app.models import Job, Resume
from app.models.job_match import JobMatch
from agents.job_scraper_agent import JobScraperAgent
from agents.job_matcher_agent import JobMatcherAgent  # ← NEW IMPORT

router = APIRouter()

# Get API keys from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class JobScrapeRequest(BaseModel):
    """Request model for scraping jobs"""
    job_title: str = Field(..., description="Job title or keywords to search")
    location: Optional[str] = Field(None, description="Location (e.g., 'Mumbai, India')")
    num_pages: int = Field(1, ge=1, le=5, description="Number of pages to fetch (1-5)")
    employment_type: Optional[str] = Field(None, description="FULLTIME, PARTTIME, CONTRACTOR, INTERN")
    remote_only: bool = Field(False, description="Filter for remote jobs only")
    date_posted: str = Field("all", description="all, today, 3days, week, month")
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_title": "Python Developer",
                "location": "Mumbai, India",
                "num_pages": 2,
                "employment_type": "FULLTIME",
                "remote_only": False,
                "date_posted": "week"
            }
        }


class JobScrapeForResumeRequest(BaseModel):
    """Request model for scraping jobs based on resume + preferences"""
    resume_id: int = Field(..., description="ID of the parsed resume")
    num_pages: int = Field(2, ge=1, le=5, description="Number of pages to fetch per search")
    date_posted: str = Field("week", description="all, today, 3days, week, month")
    
    # Optional overrides (if user wants to change preferences)
    override_location: Optional[str] = Field(None, description="Override preferred location")
    override_work_type: Optional[str] = Field(None, description="Override work type preference")
    
    class Config:
        json_schema_extra = {
            "example": {
                "resume_id": 1,
                "num_pages": 2,
                "date_posted": "week"
            }
        }


class JobMatchRequest(BaseModel):
    """Request model for matching jobs to resume"""
    resume_id: int = Field(..., description="ID of the resume to match")
    
    class Config:
        json_schema_extra = {
            "example": {
                "resume_id": 1
            }
        }


# ============================================================================
# EXISTING ENDPOINTS (Your original routes)
# ============================================================================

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
    Create a new job listing (manual creation for testing)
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


# ============================================================================
# JOB SCRAPER ENDPOINTS
# ============================================================================

@router.post("/scrape")
async def scrape_jobs(
    request: JobScrapeRequest,
    db: Session = Depends(get_db)
):
    """
    🆕 Scrape jobs using Job Scraper Agent
    
    This endpoint triggers the Job Scraper Agent to fetch jobs from multiple sources
    (LinkedIn, Indeed, Naukri, Glassdoor, etc.) via JSearch API and stores them in the database.
    
    Example:
        POST /jobs/scrape
        {
            "job_title": "Python Developer",
            "location": "Mumbai, India",
            "num_pages": 2,
            "employment_type": "FULLTIME",
            "remote_only": false,
            "date_posted": "week"
        }
    """
    try:
        if not RAPIDAPI_KEY:
            raise HTTPException(
                status_code=500, 
                detail="RAPIDAPI_KEY not configured. Please add it to your .env file"
            )
        
        # Initialize Job Scraper Agent
        agent = JobScraperAgent(
            db_session=db,
            gemini_api_key=GEMINI_API_KEY,
            rapidapi_key=RAPIDAPI_KEY
        )
        
        # Scrape jobs
        result = agent.scrape_jobs(
            job_title=request.job_title,
            location=request.location,
            num_pages=request.num_pages,
            employment_type=request.employment_type,
            remote_only=request.remote_only,
            date_posted=request.date_posted
        )
        
        if result["status"] == "error":
            raise HTTPException(status_code=500, detail=result.get("message", "Error scraping jobs"))
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/filter")
async def search_jobs(
    title: Optional[str] = Query(None, description="Filter by job title"),
    company: Optional[str] = Query(None, description="Filter by company name"),
    location: Optional[str] = Query(None, description="Filter by location"),
    work_type: Optional[str] = Query(None, description="remote, onsite, hybrid"),
    remote_only: bool = Query(False, description="Filter for remote jobs only"),
    db: Session = Depends(get_db)
):
    """
    🆕 Search jobs in database by filters using Job Scraper Agent
    
    Advanced search through already scraped jobs stored in the database.
    """
    try:
        if not RAPIDAPI_KEY:
            # If RAPIDAPI_KEY not set, just do a simple database search
            query = db.query(Job).filter(Job.is_active == True)
            
            if title:
                query = query.filter(Job.title.ilike(f"%{title}%"))
            if company:
                query = query.filter(Job.company.ilike(f"%{company}%"))
            if location:
                query = query.filter(Job.location.ilike(f"%{location}%"))
            if work_type:
                query = query.filter(Job.work_type == work_type.lower())
            if remote_only:
                query = query.filter(Job.work_type == "remote")
            
            jobs = query.order_by(Job.scraped_at.desc()).all()
            
            return {
                "total": len(jobs),
                "jobs": [job.to_dict() for job in jobs]
            }
        
        # Use Job Scraper Agent for advanced search
        agent = JobScraperAgent(
            db_session=db,
            gemini_api_key=GEMINI_API_KEY,
            rapidapi_key=RAPIDAPI_KEY
        )
        
        jobs = agent.search_stored_jobs(
            title=title,
            company=company,
            location=location,
            work_type=work_type,
            remote_only=remote_only
        )
        
        return {
            "total": len(jobs),
            "jobs": [job.to_dict() for job in jobs]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_job_stats(db: Session = Depends(get_db)):
    """
    🆕 Get statistics about scraped jobs
    
    Returns counts by source platform, work type, etc.
    """
    try:
        from sqlalchemy import func
        
        total_jobs = db.query(Job).filter(Job.is_active == True).count()
        
        # Jobs by source platform
        by_source = db.query(
            Job.source_platform,
            func.count(Job.id).label('count')
        ).filter(Job.is_active == True).group_by(Job.source_platform).all()
        
        # Jobs by work type
        by_work_type = db.query(
            Job.work_type,
            func.count(Job.id).label('count')
        ).filter(Job.is_active == True).group_by(Job.work_type).all()
        
        return {
            "total_active_jobs": total_jobs,
            "by_source_platform": {source: count for source, count in by_source},
            "by_work_type": {wtype: count for wtype, count in by_work_type}
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# INTEGRATION ENDPOINT (Resume Parser + Job Scraper) 🎯
# ============================================================================

@router.post("/scrape-for-resume")
async def scrape_jobs_for_resume(
    request: JobScrapeForResumeRequest,
    db: Session = Depends(get_db)
):
    """
    🎯 COMPLETE INTEGRATION: Scrape jobs based on parsed resume + stored preferences
    
    This endpoint demonstrates the full automated workflow:
    1. Gets parsed resume data (skills, experience)
    2. Gets user preferences (desired_role, location, salary, work_type)
    3. Automatically scrapes relevant jobs using Job Scraper Agent
    4. Returns jobs matching BOTH resume skills AND user preferences
    
    Example:
        POST /jobs/scrape-for-resume
        {
            "resume_id": 1,
            "num_pages": 2,
            "date_posted": "week"
        }
    
    The system will automatically use:
    - Skills from parsed resume
    - desired_role from preferences
    - preferred_location from preferences
    - work_type from preferences
    - salary range from preferences
    """
    try:
        # Step 1: Get the resume from database
        resume = db.query(Resume).filter(Resume.id == request.resume_id).first()
        
        if not resume:
            raise HTTPException(status_code=404, detail=f"Resume with id {request.resume_id} not found")
        
        # Step 2: Get user preferences from Resume table
        desired_role = resume.desired_role
        preferred_location = request.override_location or resume.preferred_location
        min_salary = resume.min_salary
        max_salary = resume.max_salary
        work_type = request.override_work_type or resume.work_type
        
        # Step 3: Extract skills from parsed resume
        skills = []
        
        if resume.skills:
            skills = resume.skills if isinstance(resume.skills, list) else []
        elif resume.parsed_data and isinstance(resume.parsed_data, dict):
            skills = resume.parsed_data.get('skills', [])
        
        # Step 4: Generate search queries based on desired_role and skills
        search_queries = []
        
        # Primary search: Use desired_role from preferences
        if desired_role:
            search_queries.append(desired_role)
        
        # Secondary searches: Use top skills to generate variations
        if skills:
            primary_skills = skills[:2]  # Top 2 skills
            for skill in primary_skills:
                skill_lower = skill.lower()
                # Generate relevant job titles based on skills
                if skill_lower in ['python', 'django', 'flask', 'fastapi']:
                    if "Python Developer" not in search_queries:
                        search_queries.append("Python Developer")
                elif skill_lower in ['java', 'spring', 'hibernate']:
                    if "Java Developer" not in search_queries:
                        search_queries.append("Java Developer")
                elif skill_lower in ['react', 'angular', 'vue', 'javascript']:
                    if "Frontend Developer" not in search_queries:
                        search_queries.append("Frontend Developer")
                elif skill_lower in ['machine learning', 'ml', 'ai', 'deep learning']:
                    if "Machine Learning Engineer" not in search_queries:
                        search_queries.append("Machine Learning Engineer")
                elif skill_lower in ['data science', 'data analysis', 'analytics']:
                    if "Data Scientist" not in search_queries:
                        search_queries.append("Data Scientist")
        
        # Fallback if no queries generated
        if not search_queries:
            search_queries = ["Software Developer"]
        
        # Limit to 3 search queries
        search_queries = search_queries[:3]
        
        # Step 5: Map work_type to employment_type
        employment_type_map = {
            "remote": "FULLTIME",
            "onsite": "FULLTIME",
            "hybrid": "FULLTIME"
        }
        employment_type = employment_type_map.get(work_type.lower() if work_type else "onsite", "FULLTIME")
        remote_only = work_type.lower() == "remote" if work_type else False
        
        # Step 6: Scrape jobs using Job Scraper Agent
        if not RAPIDAPI_KEY:
            raise HTTPException(
                status_code=500,
                detail="RAPIDAPI_KEY not configured. Cannot scrape jobs."
            )
        
        agent = JobScraperAgent(
            db_session=db,
            gemini_api_key=GEMINI_API_KEY,
            rapidapi_key=RAPIDAPI_KEY
        )
        
        all_jobs = []
        total_found = 0
        total_stored = 0
        search_details = []
        
        # Scrape jobs for each search query
        for query in search_queries:
            result = agent.scrape_jobs(
                job_title=query,
                location=preferred_location,
                num_pages=request.num_pages,
                employment_type=employment_type,
                remote_only=remote_only,
                date_posted=request.date_posted,
                resume_id=request.resume_id
            )
            
            if result["status"] == "success":
                total_found += result["jobs_found"]
                total_stored += result.get("jobs_stored", 0)
                all_jobs.extend(result["jobs"])
                
                search_details.append({
                    "query": query,
                    "jobs_found": result["jobs_found"],
                    "jobs_stored": result.get("jobs_stored", 0)
                })
        
        # Step 7: Filter jobs by salary range if specified
        filtered_jobs = all_jobs
        if min_salary or max_salary:
            filtered_jobs = []
            for job in all_jobs:
                job_min = job.get('salary_min', 0) or 0
                job_max = job.get('salary_max', 0) or 0
                
                # Include job if salary range overlaps or is not specified
                if not job_min and not job_max:
                    filtered_jobs.append(job)  # No salary info, include it
                elif min_salary and job_max and job_max >= min_salary:
                    filtered_jobs.append(job)
                elif max_salary and job_min and job_min <= max_salary:
                    filtered_jobs.append(job)
                elif not min_salary or not max_salary:
                    filtered_jobs.append(job)
        
        # Step 8: Return results
        return {
            "status": "success",
            "message": "Jobs scraped successfully based on resume and preferences",
            "resume_id": request.resume_id,
            "preferences_used": {
                "desired_role": desired_role,
                "preferred_location": preferred_location,
                "min_salary": min_salary,
                "max_salary": max_salary,
                "work_type": work_type,
                "remote_only": remote_only
            },
            "skills_extracted": skills[:5] if skills else [],
            "search_queries_used": search_queries,
            "search_details": search_details,
            "total_jobs_found": total_found,
            "total_jobs_stored": total_stored,
            "jobs_after_salary_filter": len(filtered_jobs),
            "jobs": filtered_jobs[:20]  # Return first 20 jobs
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error scraping jobs for resume: {str(e)}"
        )


# ============================================================================
# RESUME-SPECIFIC JOB VIEWS
# ============================================================================

@router.get("/resume/{resume_id}/jobs")
async def get_jobs_for_resume(
    resume_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    🆕 Get all jobs scraped for a specific resume
    
    This endpoint returns all jobs that were scraped based on a particular resume's
    skills and preferences.
    
    Example:
        GET /jobs/resume/1/jobs?skip=0&limit=20
        
    Returns:
        - Jobs scraped for resume_id = 1
        - Resume preferences used for scraping
        - Match statistics
    """
    try:
        # Get the resume
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        
        if not resume:
            raise HTTPException(status_code=404, detail=f"Resume with id {resume_id} not found")
        
        # Get jobs for this resume
        jobs_query = db.query(Job).filter(
            Job.resume_id == resume_id,
            Job.is_active == True
        )
        
        total_jobs = jobs_query.count()
        jobs = jobs_query.order_by(Job.scraped_at.desc()).offset(skip).limit(limit).all()
        
        # Get statistics
        from sqlalchemy import func
        
        jobs_by_platform = db.query(
            Job.source_platform,
            func.count(Job.id).label('count')
        ).filter(
            Job.resume_id == resume_id,
            Job.is_active == True
        ).group_by(Job.source_platform).all()
        
        jobs_by_work_type = db.query(
            Job.work_type,
            func.count(Job.id).label('count')
        ).filter(
            Job.resume_id == resume_id,
            Job.is_active == True
        ).group_by(Job.work_type).all()
        
        return {
            "status": "success",
            "resume_id": resume_id,
            "resume_preferences": {
                "filename": resume.filename,
                "desired_role": resume.desired_role,
                "preferred_location": resume.preferred_location,
                "min_salary": resume.min_salary,
                "max_salary": resume.max_salary,
                "work_type": resume.work_type,
                "uploaded_at": resume.created_at.isoformat() if resume.created_at else None
            },
            "total_jobs_for_resume": total_jobs,
            "showing": len(jobs),
            "statistics": {
                "by_platform": {platform: count for platform, count in jobs_by_platform},
                "by_work_type": {wtype: count for wtype, count in jobs_by_work_type}
            },
            "jobs": [job.to_dict() for job in jobs]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving jobs for resume: {str(e)}"
        )


@router.get("/resume/{resume_id}/stats")
async def get_resume_job_stats(
    resume_id: int,
    db: Session = Depends(get_db)
):
    """
    🆕 Get statistics for jobs scraped for a specific resume
    
    Returns summary statistics without the full job list.
    """
    try:
        from sqlalchemy import func
        
        # Verify resume exists
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail=f"Resume with id {resume_id} not found")
        
        # Get total jobs
        total_jobs = db.query(Job).filter(
            Job.resume_id == resume_id,
            Job.is_active == True
        ).count()
        
        # Get statistics
        by_platform = db.query(
            Job.source_platform,
            func.count(Job.id).label('count')
        ).filter(
            Job.resume_id == resume_id,
            Job.is_active == True
        ).group_by(Job.source_platform).all()
        
        by_work_type = db.query(
            Job.work_type,
            func.count(Job.id).label('count')
        ).filter(
            Job.resume_id == resume_id,
            Job.is_active == True
        ).group_by(Job.work_type).all()
        
        # Get unique companies
        unique_companies = db.query(func.count(func.distinct(Job.company))).filter(
            Job.resume_id == resume_id,
            Job.is_active == True
        ).scalar()
        
        return {
            "resume_id": resume_id,
            "resume_filename": resume.filename,
            "desired_role": resume.desired_role,
            "total_jobs_scraped": total_jobs,
            "unique_companies": unique_companies,
            "by_source_platform": {platform: count for platform, count in by_platform},
            "by_work_type": {wtype: count for wtype, count in by_work_type}
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# 🆕🆕🆕 JOB MATCHER ENDPOINTS (NEW!) 🆕🆕🆕
# ============================================================================

@router.post("/match")
async def match_jobs_for_resume(
    request: JobMatchRequest,
    db: Session = Depends(get_db)
):
    """
    🎯 NEW: Match and rank jobs for a specific resume using AI
    
    **Process:**
    1. Fetch resume data and preferences
    2. Fetch all jobs scraped for this resume (WHERE resume_id = X)
    3. Calculate match scores using hybrid algorithm:
       - Skills: Sentence Transformers (semantic matching) - 40%
       - Experience: Rule-based - 20%
       - Location: Rule-based - 15%
       - Salary: Rule-based - 15%
       - Work Type: Rule-based - 10%
    4. Return ranked jobs (highest match first)
    
    **Example:**
        POST /jobs/match
        {
            "resume_id": 1
        }
    
    **Returns:**
    - total_jobs: Total number of jobs matched
    - top_matches: Top 20 jobs with match scores
    - matching_stats: High/medium/low match counts
    - resume_info: Resume details
    - preferences: User preferences used for matching
    """
    
    try:
        # ========================================
        # 1. Fetch Resume
        # ========================================
        resume = db.query(Resume).filter(Resume.id == request.resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail=f"Resume with ID {request.resume_id} not found")
        
        # ========================================
        # 2. Fetch Jobs for This Resume
        # ========================================
        jobs = db.query(Job).filter(Job.resume_id == request.resume_id).all()
        
        if not jobs:
            return {
                "message": "No jobs found for this resume. Please scrape jobs first using /scrape-for-resume endpoint.",
                "resume_id": request.resume_id,
                "total_jobs": 0,
                "matched_jobs": []
            }
        
        print(f"\n🎯 Matching {len(jobs)} jobs for Resume ID: {request.resume_id}")
        
        # ========================================
        # 3. Prepare Data for Matcher
        # ========================================
        
        # Resume data
        resume_data = {
            "skills": resume.skills,
            "experience": resume.experience,
            "parsed_data": resume.parsed_data,
            "total_experience_years": None  # Will be extracted by matcher
        }
        
        # User preferences
        preferences = {
            "desired_role": resume.desired_role,
            "preferred_location": resume.preferred_location,
            "min_salary": resume.min_salary,
            "max_salary": resume.max_salary,
            "work_type": resume.work_type
        }
        
        # Convert jobs to dict format
        jobs_data = []
        for job in jobs:
            job_dict = {
                "id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "description": job.description,
                "requirements": job.requirements,
                "skills_required": job.skills_required,
                "experience_required": job.experience_required,
                "salary_min": job.salary_min,
                "salary_max": job.salary_max,
                "work_type": job.work_type,
                "job_url": job.job_url,
                "source_platform": job.source_platform,
                "posted_date": job.posted_date,
                "scraped_at": job.scraped_at
            }
            jobs_data.append(job_dict)
        
        # ========================================
        # 4. Initialize Matcher and Match Jobs
        # ========================================
        matcher = JobMatcherAgent()
        matched_jobs = matcher.match_jobs(
            resume_data=resume_data,
            preferences=preferences,
            jobs=jobs_data
        )
        
        # ========================================
        # 5. Store Match Results in Database
        # ========================================
        from app.models.job_match import JobMatch
        
        for job_match in matched_jobs:
            # Determine match category
            match_category = JobMatch.get_match_category(job_match['match_score'])
            
            # Check if match already exists
            existing_match = db.query(JobMatch).filter(
                JobMatch.job_id == job_match['id'],
                JobMatch.resume_id == request.resume_id
            ).first()
            
            if existing_match:
                # Update existing match
                existing_match.match_score = job_match['match_score']
                existing_match.skills_score = job_match['match_breakdown']['skills']
                existing_match.experience_score = job_match['match_breakdown']['experience']
                existing_match.location_score = job_match['match_breakdown']['location']
                existing_match.salary_score = job_match['match_breakdown']['salary']
                existing_match.work_type_score = job_match['match_breakdown']['work_type']
                existing_match.match_category = match_category
                existing_match.matched_at = func.now()
            else:
                # Create new match
                new_match = JobMatch(
                    job_id=job_match['id'],
                    resume_id=request.resume_id,
                    match_score=job_match['match_score'],
                    skills_score=job_match['match_breakdown']['skills'],
                    experience_score=job_match['match_breakdown']['experience'],
                    location_score=job_match['match_breakdown']['location'],
                    salary_score=job_match['match_breakdown']['salary'],
                    work_type_score=job_match['match_breakdown']['work_type'],
                    match_category=match_category
                )
                db.add(new_match)
        
        # Commit all matches to database
        db.commit()
        
        print(f"✅ Stored {len(matched_jobs)} match results in database")
        
        # ========================================
        # 6. Calculate Statistics
        # ========================================
        
        # Calculate statistics
        avg_score = sum(j['match_score'] for j in matched_jobs) / len(matched_jobs) if matched_jobs else 0
        high_matches = len([j for j in matched_jobs if j['match_score'] >= 80])
        medium_matches = len([j for j in matched_jobs if 60 <= j['match_score'] < 80])
        low_matches = len([j for j in matched_jobs if j['match_score'] < 60])
        
        # ========================================
        # 7. Return ALL Ranked Jobs
        # ========================================
        return {
            "success": True,
            "message": f"Successfully matched and ranked {len(matched_jobs)} jobs",
            "resume_id": request.resume_id,
            "resume_info": {
                "id": resume.id,
                "filename": resume.filename,
                "desired_role": resume.desired_role,
                "skills_count": len(resume.skills) if resume.skills else (
                    len(resume.parsed_data.get('skills', [])) if resume.parsed_data and isinstance(resume.parsed_data, dict) else 0
                )
            },
            "preferences": preferences,
            "matching_stats": {
                "total_jobs": len(matched_jobs),
                "average_match_score": round(avg_score, 2),
                "high_matches": high_matches,  # 80%+
                "medium_matches": medium_matches,  # 60-79%
                "low_matches": low_matches  # <60%
            },
            "ranked_jobs": matched_jobs  # ← ALL jobs ranked by match score (highest first)
        }
        
    except Exception as e:
        print(f"❌ Error in match_jobs_for_resume: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error matching jobs: {str(e)}")


@router.get("/resume/{resume_id}/top-matches")
async def get_top_matches(
    resume_id: int,
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """
    🆕 NEW: Get only the top N matched jobs for a resume
    
    Lighter endpoint than /match - use when you only need top results
    for dashboard widgets or quick previews.
    
    **Example:**
        GET /jobs/resume/1/top-matches?limit=5
        
    **Returns:**
    - Top N jobs with highest match scores
    - Average match score
    - Total jobs matched
    """
    
    # Create request object
    match_request = JobMatchRequest(resume_id=resume_id)
    
    # Call the main matching endpoint
    result = await match_jobs_for_resume(request=match_request, db=db)
    
    # Return only top N matches
    return {
        "resume_id": resume_id,
        "total_matched": result["matching_stats"]["total_jobs"],
        "top_matches": result["ranked_jobs"][:limit],  # ← Get from ranked_jobs
        "average_score": result["matching_stats"]["average_match_score"]
    }


@router.get("/resume/{resume_id}/matched-jobs")
async def get_stored_matched_jobs(
    resume_id: int,
    category: Optional[str] = Query(None, description="Filter by category: 'high', 'medium', 'low'"),
    min_score: Optional[float] = Query(None, ge=0, le=100, description="Minimum match score"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    🆕 NEW: Get stored match results from database (FAST!)
    
    This endpoint retrieves previously calculated match results from the database.
    Much faster than re-calculating matches every time.
    
    **Use this when:**
    - User wants to view their matched jobs again
    - Filtering/sorting matched jobs
    - Dashboard displays
    
    **Filters:**
    - category: 'high' (80%+), 'medium' (60-79%), 'low' (<60%)
    - min_score: Only show jobs with score >= min_score
    
    **Example:**
        GET /jobs/resume/1/matched-jobs?category=high&limit=10
        GET /jobs/resume/1/matched-jobs?min_score=70
        
    **Returns:**
    - Stored match results with scores
    - Job details
    - Match breakdown
    """
    
    try:
        from sqlalchemy import func
        
        # Verify resume exists
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail=f"Resume with ID {resume_id} not found")
        
        # Build query
        query = db.query(JobMatch, Job).join(Job).filter(
            JobMatch.resume_id == resume_id
        )
        
        # Apply filters
        if category:
            if category not in ['high', 'medium', 'low']:
                raise HTTPException(status_code=400, detail="Category must be 'high', 'medium', or 'low'")
            query = query.filter(JobMatch.match_category == category)
        
        if min_score is not None:
            query = query.filter(JobMatch.match_score >= min_score)
        
        # Order by match score (highest first)
        query = query.order_by(JobMatch.match_score.desc())
        
        # Get total count
        total_count = query.count()
        
        # Paginate
        results = query.offset(skip).limit(limit).all()
        
        # Build response
        matched_jobs = []
        for job_match, job in results:
            job_data = job.to_dict()
            job_data['match_score'] = round(job_match.match_score, 2)
            job_data['match_breakdown'] = {
                'skills': round(job_match.skills_score, 2) if job_match.skills_score else None,
                'experience': round(job_match.experience_score, 2) if job_match.experience_score else None,
                'location': round(job_match.location_score, 2) if job_match.location_score else None,
                'salary': round(job_match.salary_score, 2) if job_match.salary_score else None,
                'work_type': round(job_match.work_type_score, 2) if job_match.work_type_score else None
            }
            job_data['match_category'] = job_match.match_category
            job_data['matched_at'] = job_match.matched_at.isoformat() if job_match.matched_at else None
            matched_jobs.append(job_data)
        
        # Calculate stats
        if total_count > 0:
            avg_score = db.query(func.avg(JobMatch.match_score)).filter(
                JobMatch.resume_id == resume_id
            ).scalar()
            
            high_count = db.query(func.count(JobMatch.id)).filter(
                JobMatch.resume_id == resume_id,
                JobMatch.match_category == 'high'
            ).scalar()
            
            medium_count = db.query(func.count(JobMatch.id)).filter(
                JobMatch.resume_id == resume_id,
                JobMatch.match_category == 'medium'
            ).scalar()
            
            low_count = db.query(func.count(JobMatch.id)).filter(
                JobMatch.resume_id == resume_id,
                JobMatch.match_category == 'low'
            ).scalar()
        else:
            avg_score = 0
            high_count = medium_count = low_count = 0
        
        return {
            "success": True,
            "resume_id": resume_id,
            "total_matched_jobs": total_count,
            "showing": len(matched_jobs),
            "filters_applied": {
                "category": category,
                "min_score": min_score
            },
            "statistics": {
                "average_score": round(avg_score, 2) if avg_score else 0,
                "high_matches": high_count,
                "medium_matches": medium_count,
                "low_matches": low_count
            },
            "matched_jobs": matched_jobs
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error retrieving stored matches: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error retrieving matches: {str(e)}")