"""
Job Scraper Agent - Fetches job listings using CrewAI + JSearch API
Complete file: backend/agents/job_scraper_agent.py
"""

import json
from typing import List, Dict, Optional
from datetime import datetime
from crewai import Agent, Task, Crew
from langchain_google_genai import ChatGoogleGenerativeAI
from sqlalchemy.orm import Session
import logging
import os

from app.services.jsearch_client import JSearchClient
from app.models import Job

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Workaround: CrewAI requires OpenAI key even when using Gemini
os.environ["OPENAI_API_KEY"] = "dummy"


class JobScraperAgent:
    """
    Job Scraper Agent using CrewAI
    Fetches job listings from LinkedIn, Indeed, Naukri, Glassdoor via JSearch API
    """
    
    def __init__(self, db_session: Session, gemini_api_key: str, rapidapi_key: str):
        self.db_session = db_session
        self.jsearch_client = JSearchClient(api_key=rapidapi_key)
        
        # Initialize Gemini LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=gemini_api_key,
            temperature=0.3
        )
        
        # Create the Job Scraper Agent
        self.agent = Agent(
            role="Job Market Researcher",
            goal="Find and retrieve relevant job postings from multiple job boards based on user preferences",
            backstory="""You are an expert job market researcher with deep knowledge of 
            various job boards and recruiting platforms. You excel at finding relevant 
            job opportunities by understanding job titles, locations, and industry trends. 
            You aggregate jobs from LinkedIn, Indeed, Naukri, Glassdoor, and other platforms 
            to provide comprehensive job listings.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def scrape_jobs(
        self,
        job_title: str,
        location: Optional[str] = None,
        num_pages: int = 1,
        employment_type: Optional[str] = None,
        remote_only: bool = False,
        date_posted: str = "all",
        resume_id: Optional[int] = None  # ← ADD THIS PARAMETER
    ) -> Dict:
        """
        Main method to scrape jobs using the CrewAI agent
        
        Args:
            job_title: Job title or keywords to search
            location: Location (e.g., "Mumbai, India")
            num_pages: Number of pages to fetch (1-5)
            employment_type: FULLTIME, PARTTIME, CONTRACTOR, INTERN
            remote_only: Filter for remote jobs only
            date_posted: all, today, 3days, week, month
            resume_id: ID of resume that triggered this scrape (optional)
            
        Returns:
            Dict with status and job data
        """
        logger.info(f"🔍 Job Scraper Agent: Searching for '{job_title}' in '{location}'")
        
        try:
            # Fetch jobs from JSearch API
            raw_results = self.jsearch_client.search_jobs(
                query=job_title,
                location=location,
                num_pages=num_pages,
                employment_types=employment_type,
                remote_jobs_only=remote_only,
                date_posted=date_posted
            )
            
            if raw_results.get("status") == "error":
                logger.error(f"Error from JSearch API: {raw_results.get('message')}")
                return {
                    "status": "error",
                    "message": raw_results.get("message"),
                    "jobs_found": 0,
                    "jobs": []
                }
            
            # Parse and store jobs
            raw_jobs = raw_results.get("data", [])
            parsed_jobs = []
            stored_count = 0
            skipped_count = 0
            
            for raw_job in raw_jobs:
                try:
                    # Parse job data
                    parsed_job = self.jsearch_client.parse_job_data(raw_job)
                    
                    # Skip if essential fields are missing
                    if not parsed_job.get("title") or not parsed_job.get("company"):
                        logger.warning(f"Skipping job with missing title or company")
                        skipped_count += 1
                        continue
                    
                    parsed_jobs.append(parsed_job)
                    
                    # Store in database (PASS resume_id)
                    if self._store_job(parsed_job, resume_id=resume_id):  # ← PASS resume_id HERE
                        stored_count += 1
                    else:
                        skipped_count += 1
                        
                except Exception as e:
                    logger.error(f"Error processing job: {e}")
                    skipped_count += 1
                    continue
            
            logger.info(f"✅ Found {len(parsed_jobs)} jobs, stored {stored_count} new, skipped {skipped_count} duplicates")
            
            return {
                "status": "success",
                "jobs_found": len(parsed_jobs),
                "jobs_stored": stored_count,
                "jobs_skipped": skipped_count,
                "jobs": parsed_jobs
            }
            
        except Exception as e:
            logger.error(f"Error in Job Scraper Agent: {e}")
            return {
                "status": "error",
                "message": str(e),
                "jobs_found": 0,
                "jobs": []
            }
    
    def _store_job(self, job_data: Dict, resume_id: Optional[int] = None) -> bool:  # ← ADD resume_id parameter
        """
        Store job in PostgreSQL database
        
        Args:
            job_data: Parsed job data
            resume_id: ID of resume that triggered this scrape (optional)
            
        Returns:
            True if stored successfully, False if duplicate
        """
        try:
            # Check if job already exists (by external_job_id)
            existing_job = self.db_session.query(Job).filter(
                Job.external_job_id == job_data["external_job_id"]
            ).first()
            
            if existing_job:
                logger.debug(f"Job {job_data['external_job_id']} already exists, skipping")
                return False
            
            # Create new job entry
            new_job = Job(
                resume_id=resume_id,  # ← ADD THIS LINE (link to resume)
                title=job_data["title"],
                company=job_data["company"],
                location=job_data["location"],
                salary_min=job_data["salary_min"],
                salary_max=job_data["salary_max"],
                work_type=job_data["work_type"],
                description=job_data["description"],
                requirements=job_data["requirements"],
                skills_required=job_data["skills_required"],
                experience_required=job_data["experience_required"],
                job_url=job_data["job_url"],
                source_platform=job_data["source_platform"],
                external_job_id=job_data["external_job_id"],
                posted_date=job_data["posted_date"],
                is_active=True
            )
            
            self.db_session.add(new_job)
            self.db_session.commit()
            
            logger.debug(f"✅ Stored job: {job_data['title']} at {job_data['company']} (resume_id: {resume_id})")
            return True
            
        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Error storing job in database: {e}")
            return False
    
    def get_all_jobs(self, limit: int = 100, active_only: bool = True) -> List[Job]:
        """Retrieve all jobs from database"""
        try:
            query = self.db_session.query(Job)
            
            if active_only:
                query = query.filter(Job.is_active == True)
            
            jobs = query.order_by(Job.scraped_at.desc()).limit(limit).all()
            return jobs
        except Exception as e:
            logger.error(f"Error retrieving jobs: {e}")
            return []
    
    def get_job_by_id(self, job_id: int) -> Optional[Job]:
        """Get a specific job by database ID"""
        try:
            return self.db_session.query(Job).filter(Job.id == job_id).first()
        except Exception as e:
            logger.error(f"Error retrieving job: {e}")
            return None
    
    def search_stored_jobs(
        self,
        title: Optional[str] = None,
        company: Optional[str] = None,
        location: Optional[str] = None,
        work_type: Optional[str] = None,
        remote_only: bool = False
    ) -> List[Job]:
        """Search jobs in the database by filters"""
        try:
            query = self.db_session.query(Job).filter(Job.is_active == True)
            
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
            
            return query.order_by(Job.scraped_at.desc()).all()
            
        except Exception as e:
            logger.error(f"Error searching jobs: {e}")
            return []