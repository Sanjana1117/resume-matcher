# backend/app/storage.py

"""
Simple in-memory storage for resumes.

For this one-day MVP we store resumes in a Python list.
In a real system this would be a database (PostgreSQL, MongoDB, etc.).
"""

from typing import List, Optional
from .models import Resume


# Global list to hold all resumes for the current process
RESUMES: List[Resume] = []


def add_resume(resume: Resume) -> None:
    
    #Add a new resume to the in-memory list.
    
    RESUMES.append(resume)


def list_resumes() -> List[Resume]:
    
    #Return all stored resumes.
    
    return RESUMES


def get_resume_by_id(resume_id: str) -> Optional[Resume]:
    
    #Find a resume by its ID. Return None if not found.
    
    for r in RESUMES:
        if r.id == resume_id:
            return r
    return None
