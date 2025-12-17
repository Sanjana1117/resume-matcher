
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

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .models import UploadResponse, Resume, MatchRequest, MatchResult, ResumeUpdateRequest, ResumeComparisonResult
from .storage import add_resume, list_resumes, get_resume_by_id, update_resume
from .services.parser import parse_resume_file, extraction_confidence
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

# Allow frontend (Streamlit) and local tools to call the API.[web:57]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for demo only; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Health check
# -----------------------------

@app.get("/health")
async def health_check():
    """
    Simple health endpoint to check if the API is running.
    """
    return {"status": "ok"}


# -----------------------------
# Resume upload and parsing
# -----------------------------

@app.post("/api/resumes/upload", response_model=UploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    """
    Upload a resume file (PDF/DOC/DOCX).

    The file is saved temporarily, parsed using pyresparser,
    normalized into our Resume model, and stored in memory.
    """
    # Basic validation of file extension
    filename_lower = file.filename.lower()
    if not filename_lower.endswith((".pdf", ".doc", ".docx")):
        raise HTTPException(status_code=400, detail="Only PDF/DOC/DOCX files are supported.")

    # Ensure a temporary directory exists
    tmp_dir = Path("tmp_resumes")
    tmp_dir.mkdir(exist_ok=True)

    # Save uploaded file to disk
    tmp_path = tmp_dir / filename_lower
    with tmp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Parse the resume using our parser service.[web:14][web:31][web:5]
    try:
        resume: Resume = parse_resume_file(tmp_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {e}")

    # Store the parsed resume in memory
    add_resume(resume)

    # Return a friendly message plus the parsed resume
    return {
    "message": "Resume uploaded and parsed successfully.",
    "resume": resume,
    "confidence": extraction_confidence(resume)
}

# -----------------------------
# List all resumes
# -----------------------------

@app.get("/api/resumes", response_model=List[Resume])
async def get_resumes():
    """
    Return all stored resumes.
    """
    return list_resumes()

@app.put("/api/resumes/{resume_id}", response_model=Resume)
async def update_resume_fields(resume_id: str, request: ResumeUpdateRequest):
    resume = update_resume(resume_id, request.dict())
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume


@app.get("/api/resumes/compare", response_model=ResumeComparisonResult)
async def compare_two_resumes(left_id: str, right_id: str):
    left = get_resume_by_id(left_id)
    right = get_resume_by_id(right_id)

    if not left or not right:
        raise HTTPException(status_code=404, detail="One or both resumes not found")

    return compare_resumes(left, right)


# -----------------------------
# Match job description to resumes
# -----------------------------

@app.post("/api/jobs/match", response_model=List[MatchResult])
async def match_job(request: MatchRequest):
    """
    Given a job description and an optional list of resume IDs,
    compute similarity scores and return ranked candidates.
    """
    # Select which resumes to match against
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
        

    # Use the matcher service to compute similarity scores.[web:47][web:60][web:56]
    results = compute_similarity(request.job, target_resumes)
    
    return results
