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
    manually_corrected: bool = False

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
    job: str
    resume_ids: Optional[List[str]] = None
    
class MatchResult(BaseModel):
    resume_id: str
    candidate_name: Optional[str] = None
    match_score: int
    matched_skills: List[str]
    missing_skills: List[str]
    extra_skills: List[str]
    
class ResumeUpdateRequest(BaseModel):
    name: Optional[str] = None
    skills: Optional[List[str]] = None
    total_experience: Optional[float] = None
    education: Optional[List[str]] = None

class ResumeComparisonResult(BaseModel):
    left_resume_id: str
    right_resume_id: str

    # ✅ New (human-friendly)
    left_candidate_name: Optional[str] = None
    right_candidate_name: Optional[str] = None

    common_skills: List[str]
    left_only_skills: List[str]
    right_only_skills: List[str]
    experience_diff: Optional[float] = None



