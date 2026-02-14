"""
JSearch API Client - Fetches jobs from LinkedIn, Indeed, Naukri via JSearch API
Create this NEW file: backend/services/jsearch_client.py
"""

import requests
from typing import Dict, Optional
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JSearchClient:
    """
    Client for JSearch API (RapidAPI)
    Aggregates jobs from LinkedIn, Indeed, Glassdoor, Naukri, etc.
    """
    
    BASE_URL = "https://jsearch.p.rapidapi.com"
    
    def __init__(self, api_key: str, api_host: str = "jsearch.p.rapidapi.com"):
        self.api_key = api_key
        self.api_host = api_host
        self.headers = {
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": api_host
        }
    
    def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        page: int = 1,
        num_pages: int = 1,
        employment_types: Optional[str] = None,  # FULLTIME, PARTTIME, CONTRACTOR
        remote_jobs_only: bool = False,
        date_posted: Optional[str] = None  # all, today, 3days, week, month
    ) -> Dict:
        """
        Search for jobs using JSearch API
        
        Args:
            query: Job title or keywords (e.g., "Python Developer")
            location: Location (e.g., "Mumbai, India")
            page: Page number (default: 1)
            num_pages: Number of pages to fetch (default: 1)
            employment_types: Filter by employment type
            remote_jobs_only: Filter remote jobs only
            date_posted: Filter by posting date
            
        Returns:
            Dict containing job listings
        """
        endpoint = f"{self.BASE_URL}/search"
        
        # Build search query
        search_query = query
        if location:
            search_query = f"{query} in {location}"
        
        params = {
            "query": search_query,
            "page": str(page),
            "num_pages": str(num_pages),
        }
        
        # Add optional filters
        if employment_types:
            params["employment_types"] = employment_types
        if remote_jobs_only:
            params["remote_jobs_only"] = "true"
        if date_posted:
            params["date_posted"] = date_posted
        
        try:
            logger.info(f"Searching jobs: {search_query}")
            response = requests.get(endpoint, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Found {len(data.get('data', []))} jobs")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching jobs from JSearch: {e}")
            return {"status": "error", "message": str(e), "data": []}
    
    def parse_job_data(self, raw_job: Dict) -> Dict:
        """
        Parse raw job data from JSearch into format compatible with your Job model
        
        Args:
            raw_job: Raw job data from JSearch API
            
        Returns:
            Parsed job data matching your database schema
        """
        # Determine work_type from remote flag and employment type
        work_type = "remote" if raw_job.get("job_is_remote", False) else "onsite"
        
        # Parse salary
        salary_min = raw_job.get("job_min_salary")
        salary_max = raw_job.get("job_max_salary")
        
        # Convert to integers if they exist
        if salary_min and isinstance(salary_min, (int, float)):
            salary_min = int(salary_min)
        if salary_max and isinstance(salary_max, (int, float)):
            salary_max = int(salary_max)
        
        # Get location
        location = raw_job.get("job_city") or raw_job.get("job_state") or raw_job.get("job_country")
        
        # Extract skills from description or highlights
        skills_required = raw_job.get("job_required_skills", [])
        if not skills_required:
            # Try to get from highlights
            highlights = raw_job.get("job_highlights", {})
            qualifications = highlights.get("Qualifications", [])
            if qualifications:
                skills_required = qualifications
        
        return {
            "title": raw_job.get("job_title"),
            "company": raw_job.get("employer_name"),
            "location": location,
            "salary_min": salary_min,
            "salary_max": salary_max,
            "work_type": work_type,
            "description": raw_job.get("job_description"),
            "requirements": None,  # Can be extracted from description if needed
            "skills_required": skills_required if skills_required else None,
            "experience_required": raw_job.get("job_required_experience", {}).get("required_experience_in_months"),
            "job_url": raw_job.get("job_apply_link"),
            "source_platform": raw_job.get("job_publisher", "JSearch"),
            "external_job_id": raw_job.get("job_id"),
            "posted_date": self._parse_date(raw_job.get("job_posted_at_datetime_utc")),
        }
    
    def _parse_date(self, date_string: Optional[str]) -> Optional[datetime]:
        """Parse date string to datetime object"""
        if not date_string:
            return None
        try:
            return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        except:
            return None