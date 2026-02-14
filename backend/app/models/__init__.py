"""
COMPLETE Models __init__.py - WITH JobMatch
File: backend/app/models/__init__.py
"""

from .user import User
from .resume import Resume
from .job import Job
from .application import Application
from .job_match import JobMatch  # ← NEW

__all__ = ["User", "Resume", "Job", "Application", "JobMatch"]  # ← Added JobMatch