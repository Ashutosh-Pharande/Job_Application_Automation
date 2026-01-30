from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Resume, User
from agents.resume_parser_agent import resume_parser_agent
from typing import Optional
import os
import shutil
from datetime import datetime

router = APIRouter()

# Directory to store uploaded resumes
UPLOAD_DIR = "uploads/resumes"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    desired_role: str = Form(...),
    preferred_location: str = Form(...),
    min_salary: Optional[int] = Form(None),
    max_salary: Optional[int] = Form(None),
    work_type: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Upload resume, parse it using AI, and save preferences
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Generate unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # For now, use dummy user ID
    # TODO: Replace with actual authenticated user
    user_id = 1
    
    # Create resume record
    resume = Resume(
        user_id=user_id,
        filename=file.filename,
        file_path=file_path,
        desired_role=desired_role,
        preferred_location=preferred_location,
        min_salary=min_salary,
        max_salary=max_salary,
        work_type=work_type
    )
    
    db.add(resume)
    db.commit()
    db.refresh(resume)
    
    # Parse resume using AI Agent (asynchronously in background)
    try:
        print(f"🤖 Starting resume parsing for: {file.filename}")
        parsed_result = resume_parser_agent.parse_resume(file_path)
        
        # Update resume with parsed data
        resume.parsed_data = parsed_result.get("parsed_data")
        resume.skills = parsed_result.get("skills")
        resume.experience = parsed_result.get("experience")
        resume.education = parsed_result.get("education")
        resume.projects = parsed_result.get("projects")
        
        db.commit()
        db.refresh(resume)
        
        print(f"✅ Resume parsed successfully! Extracted {len(parsed_result.get('skills', []))} skills")
        
        return {
            "message": "Resume uploaded and parsed successfully",
            "resume_id": resume.id,
            "filename": resume.filename,
            "status": "parsed",
            "parsed_data": {
                "skills_count": len(resume.skills) if resume.skills else 0,
                "experience_count": len(resume.experience) if resume.experience else 0,
                "education_count": len(resume.education) if resume.education else 0
            }
        }
    
    except Exception as e:
        print(f"❌ Error parsing resume: {e}")
        return {
            "message": "Resume uploaded but parsing failed",
            "resume_id": resume.id,
            "filename": resume.filename,
            "status": "parsing_failed",
            "error": str(e)
        }

@router.get("/{resume_id}")
def get_resume(resume_id: int, db: Session = Depends(get_db)):
    """
    Get resume details by ID
    """
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    return {
        "id": resume.id,
        "filename": resume.filename,
        "desired_role": resume.desired_role,
        "preferred_location": resume.preferred_location,
        "min_salary": resume.min_salary,
        "max_salary": resume.max_salary,
        "work_type": resume.work_type,
        "parsed_data": resume.parsed_data,
        "skills": resume.skills,
        "experience": resume.experience,
        "education": resume.education,
        "projects": resume.projects,
        "created_at": resume.created_at
    }

@router.get("/")
def get_all_resumes(db: Session = Depends(get_db)):
    """
    Get all resumes for the user
    """
    # TODO: Filter by authenticated user
    user_id = 1
    
    resumes = db.query(Resume).filter(Resume.user_id == user_id).all()
    
    return {
        "total": len(resumes),
        "resumes": [
            {
                "id": r.id,
                "filename": r.filename,
                "desired_role": r.desired_role,
                "preferred_location": r.preferred_location,
                "work_type": r.work_type,
                "skills_count": len(r.skills) if r.skills else 0,
                "created_at": r.created_at
            }
            for r in resumes
        ]
    }