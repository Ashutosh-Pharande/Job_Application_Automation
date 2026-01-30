from crewai import Agent, Task, Crew, LLM
from app.config import settings
import pdfplumber
from typing import Dict, Any
import json
import re

class ResumeParserAgent:
    """
    Agent responsible for parsing resumes using CrewAI + Gemini
    """
    
    def __init__(self):
        # Configure Gemini LLM for CrewAI
        self.llm = LLM(
            model="gemini/gemini-2.5-flash",
            api_key=settings.GEMINI_API_KEY
        )
        
        # Create CrewAI Agent
        self.agent = Agent(
            role="Expert Resume Parser",
            goal="Extract structured information from candidate resumes with extremely high accuracy",
            backstory="""You are a world-class resume parser with 20+ years of experience in HR and recruitment.
            You excel at identifying skills, experience, education, and projects from any resume format.
            You understand technical skills, job titles, company names, and educational qualifications perfectly.
            You always extract complete and accurate information.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF resume
        """
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text.strip()
        except Exception as e:
            print(f"❌ Error extracting text from PDF: {e}")
            return ""
    
    def parse_resume(self, pdf_path: str) -> Dict[str, Any]:
        """
        Parse resume PDF using CrewAI agent with Gemini
        """
        print(f"📄 Extracting text from PDF: {pdf_path}")
        
        # Extract text from PDF
        resume_text = self.extract_text_from_pdf(pdf_path)
        
        if not resume_text:
            return {"error": "Could not extract text from PDF"}
        
        print(f"✅ Extracted {len(resume_text)} characters from PDF")
        print(f"🤖 CrewAI Agent parsing resume with Gemini 2.5 Flash...")
        
        # Create parsing task for CrewAI agent
        parse_task = Task(
            description=f"""Analyze this resume and extract ALL information in JSON format.

Resume Content:
{resume_text}

Extract EVERYTHING and return ONLY valid JSON (no markdown, no explanations) in this exact structure:
{{
  "personal_info": {{
    "name": "Full Name",
    "email": "email@example.com",
    "phone": "phone number",
    "location": "City, State/Country"
  }},
  "skills": ["skill1", "skill2", "skill3", ...],
  "experience": [
    {{
      "company": "Company Name",
      "position": "Job Title",
      "duration": "Start Date - End Date",
      "responsibilities": ["responsibility1", "responsibility2"]
    }}
  ],
  "education": [
    {{
      "degree": "Degree Name",
      "institution": "University/College Name",
      "year": "Graduation Year"
    }}
  ],
  "projects": [
    {{
      "name": "Project Name",
      "description": "Brief description",
      "technologies": ["tech1", "tech2"]
    }}
  ]
}}

IMPORTANT: Return ONLY the JSON. No markdown code blocks, no explanations, no extra text.""",
            expected_output="Valid JSON object with all extracted resume information",
            agent=self.agent
        )
        
        # Create crew and execute
        crew = Crew(
            agents=[self.agent],
            tasks=[parse_task],
            verbose=True
        )
        
        try:
            # Execute CrewAI task
            result = crew.kickoff()
            
            print(f"📦 CrewAI Result received")
            
            # Extract JSON from result
            result_text = str(result).strip()
            
            # Clean markdown code blocks if present
            if "```json" in result_text:
                result_text = re.sub(r'```json\s*', '', result_text)
            if "```" in result_text:
                result_text = re.sub(r'```\s*', '', result_text)
            
            # Find JSON in the response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result_text = json_match.group(0)
            
            # Parse JSON
            parsed_data = json.loads(result_text)
            
            # Extract fields for database
            final_result = {
                "parsed_data": parsed_data,
                "skills": parsed_data.get("skills", []),
                "experience": parsed_data.get("experience", []),
                "education": parsed_data.get("education", []),
                "projects": parsed_data.get("projects", [])
            }
            
            print(f"✅ CrewAI Parsing Complete!")
            print(f"   - Skills: {len(final_result['skills'])}")
            print(f"   - Experience: {len(final_result['experience'])}")
            print(f"   - Education: {len(final_result['education'])}")
            print(f"   - Projects: {len(final_result['projects'])}")
            
            return final_result
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {e}")
            print(f"Raw result: {str(result)[:500]}...")
            return {
                "error": "Failed to parse JSON from CrewAI response",
                "raw_response": str(result)[:1000]
            }
        except Exception as e:
            print(f"❌ Error during CrewAI execution: {e}")
            return {
                "error": str(e),
                "parsed_data": {},
                "skills": [],
                "experience": [],
                "education": [],
                "projects": []
            }

# Create singleton instance
resume_parser_agent = ResumeParserAgent()