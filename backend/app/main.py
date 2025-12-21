"""
FastAPI application entrypoint.

Exposes APIs to:
- Upload and parse resumes
- List stored resumes
- Match resumes to a job description using semantic similarity
"""

from pathlib import Path
import shutil
from typing import List
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .storage import delete_resume, add_resume, list_resumes, get_resume_by_id, update_resume
from .database import create_db_and_tables
from .models import (
    UploadResponse,
    Resume,
    MatchRequest,
    MatchResult,
    ResumeUpdateRequest,
    ResumeComparisonResult,
    ResumeResponse,
)
from .services.parser import parse_resume_file
from .services.matcher import compute_similarity, compare_resumes

# -----------------------------
# Create FastAPI app
# -----------------------------

app = FastAPI(
    title="Intelligent Resume Parsing & Matching API",
    version="0.1.0",
    description=(
        "Parses resumes, stores structured data, and matches candidates to job descriptions."
    ),
)

# -----------------------------
# CORS configuration
# -----------------------------

origins = [
    "https://resume-matcher-jade.vercel.app",  # Vercel frontend
    "http://localhost:5173",                   # Vite dev (if you use it)
    "http://localhost:3000",                   # React dev (optional)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # use explicit origins instead of "*"
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Health check
# -----------------------------

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# -----------------------------
# Confidence helper
# -----------------------------

def extraction_confidence(resume: Resume, ocr_used: bool) -> dict:
    """
    Compute extraction confidence for UI display.
    """
    return {
        "name": "high" if resume.name else "low",
        "skills": "high" if resume.skills else "low",
        "experience": "medium" if resume.total_experience else "low",
        "ocr_used": ocr_used,
    }

# -----------------------------
# Resume upload and parsing
# -----------------------------

@app.post("/api/resumes/upload", response_model=UploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    filename_lower = file.filename.lower()

    # 🔐 Allow PDF + Word
    if not filename_lower.endswith((".pdf", ".doc", ".docx")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF/DOC/DOCX files are supported.",
        )

    tmp_dir = Path("tmp_resumes")
    tmp_dir.mkdir(exist_ok=True)

    tmp_path = tmp_dir / f"{uuid4()}_{filename_lower}"

    try:
        # Save uploaded file to disk
        with tmp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Parse resume (parse_resume_file must support pdf + docx)
        resume, ocr_used = parse_resume_file(tmp_path)

        # Build response BEFORE DB save
        resume_response = ResumeResponse.model_validate(resume)
        confidence = extraction_confidence(resume, ocr_used)

        # Save to DB
        add_resume(resume)

        return UploadResponse(
            message="Resume uploaded and parsed successfully.",
            resume=resume_response,
            confidence=confidence,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error parsing resume: {e}",
        )
    finally:
        # Always close uploaded file handle
        file.file.close()

# -----------------------------
# List all resumes
# -----------------------------

@app.get("/api/resumes", response_model=List[Resume])
async def get_resumes():
    return list_resumes()

@app.put("/api/resumes/{resume_id}", response_model=Resume)
async def update_resume_fields(resume_id: str, request: ResumeUpdateRequest):
    resume = update_resume(resume_id, request.dict())
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume

# -----------------------------
# Resume comparison
# -----------------------------

@app.get("/api/resumes/compare", response_model=ResumeComparisonResult)
async def compare_two_resumes(left_id: str, right_id: str):
    left = get_resume_by_id(left_id)
    right = get_resume_by_id(right_id)

    if not left or not right:
        raise HTTPException(
            status_code=404,
            detail="One or both resumes not found",
        )

    return compare_resumes(left, right)

@app.delete("/api/resumes/{resume_id}")
async def delete_resume_api(resume_id: str):
    success = delete_resume(resume_id)
    if not success:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {"message": "Resume deleted successfully"}

# -----------------------------
# Match job description to resumes
# -----------------------------

@app.post("/api/jobs/match", response_model=List[MatchResult])
async def match_job(request: MatchRequest):
    """
    Given a job description and optional resume IDs,
    compute similarity scores and return ranked candidates.
    """
    if request.resume_ids:
        target_resumes: List[Resume] = []
        for rid in request.resume_ids:
            r = get_resume_by_id(rid)
            if r:
                target_resumes.append(r)

        if not target_resumes:
            raise HTTPException(
                status_code=404,
                detail="No matching resumes found for provided IDs.",
            )
    else:
        target_resumes = list_resumes()

    if not target_resumes:
        raise HTTPException(
            status_code=400,
            detail="No resumes available for matching.",
        )

    results = compute_similarity(request.job, target_resumes)
    return results
