#Import BaseModel
from typing import List, Optional
from pydantic import BaseModel

#Resume schema
class Resume(BaseModel):
    id: str
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = []
    total_experience: Optional[float] = None
    education: List[str] = []
    raw_text: Optional[str] = None

#Response after upload
class UploadResponse(BaseModel):
    message: str
    resume: Resume

#Job description input
class JobDescription(BaseModel):
    title: Optional[str] = None
    description: str

#Matching request
class MatchRequest(BaseModel):
    job: JobDescription
    resume_ids: Optional[List[str]] = None

#Matching result
class MatchResult(BaseModel):
    resume_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    score: float
    top_skills: List[str] = []

