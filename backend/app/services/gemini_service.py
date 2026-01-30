import google.generativeai as genai
from app.config import settings
import json
from typing import Dict, Any

# Configure Gemini API
genai.configure(api_key=settings.GEMINI_API_KEY)

class GeminiService:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    def parse_resume(self, resume_text: str) -> Dict[str, Any]:
        """
        Parse resume text and extract structured information using Gemini
        """
        prompt = f"""
You are an expert resume parser. Extract the following information from this resume and return it in JSON format:

Resume Text:
{resume_text}

Extract and return in this exact JSON structure:
{{
  "personal_info": {{
    "name": "",
    "email": "",
    "phone": "",
    "location": ""
  }},
  "skills": ["skill1", "skill2", "..."],
  "experience": [
    {{
      "company": "",
      "position": "",
      "duration": "",
      "responsibilities": ["resp1", "resp2"]
    }}
  ],
  "education": [
    {{
      "degree": "",
      "institution": "",
      "year": ""
    }}
  ],
  "projects": [
    {{
      "name": "",
      "description": "",
      "technologies": ["tech1", "tech2"]
    }}
  ]
}}

Only return valid JSON, no additional text or markdown formatting.
"""
        
        try:
            response = self.model.generate_content(prompt)
            # Clean the response text
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]  # Remove ```json
            if response_text.startswith("```"):
                response_text = response_text[3:]  # Remove ```
            if response_text.endswith("```"):
                response_text = response_text[:-3]  # Remove ending ```
            
            response_text = response_text.strip()
            
            # Parse JSON
            parsed_data = json.loads(response_text)
            return parsed_data
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            print(f"Response text: {response.text}")
            return {
                "error": "Failed to parse JSON from Gemini response",
                "raw_response": response.text
            }
        except Exception as e:
            print(f"Error parsing resume: {e}")
            return {
                "error": str(e)
            }
    
    def generate_cover_letter(self, resume_data: Dict, job_description: str) -> str:
        """
        Generate a personalized cover letter based on resume and job description
        """
        prompt = f"""
You are an expert cover letter writer. Generate a professional, personalized cover letter based on the following:

Candidate Information:
{json.dumps(resume_data, indent=2)}

Job Description:
{job_description}

Write a compelling cover letter that:
1. Highlights relevant skills and experience
2. Shows enthusiasm for the role
3. Demonstrates how the candidate is a good fit
4. Is professional but personable
5. Is 250-350 words long

Return only the cover letter text, no additional formatting or explanations.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error generating cover letter: {e}")
            return f"Error generating cover letter: {str(e)}"

# Create singleton instance
gemini_service = GeminiService()