#Wrapper around pyresparser to convert a resume file into our Resume model.

from pathlib import Path
import uuid
from typing import List

from pyresparser import ResumeParser  # external library to extract info from resumes[web:14][web:31]
from ..models import Resume


def _collect_education_fields(data: dict) -> List[str]:
    """
    Collect education-related fields from pyresparser output into a simple list of strings.
    """
    education_fields: List[str] = []

    # pyresparser may return degree, college_name, university etc. as list or string.[web:14][web:31][web:5]
    for key in ("degree", "college_name", "university"):
        value = data.get(key)
        if isinstance(value, list):
            education_fields.extend([str(v) for v in value])
        elif isinstance(value, str):
            education_fields.append(value)

    return education_fields


def parse_resume_file(file_path: Path) -> Resume:
    """
    Use pyresparser to parse a resume from disk and normalize it into our Resume model.

    :param file_path: Path to the resume file (PDF/DOC/DOCX)
    :return: Resume object
    """
    # Run pyresparser on the file; it returns a dictionary of extracted fields.[web:14][web:31][web:5]
    data = ResumeParser(str(file_path)).get_extracted_data()

    # Extract fields safely using dict.get()
    name = data.get("name")
    email = data.get("email")
    phone = data.get("mobile_number")
    skills = data.get("skills") or []
    total_experience = data.get("total_experience")

    # Normalize education information
    education = _collect_education_fields(data)

    # Raw text (if available); some versions include 'resume_text' or similar.[web:58]
    raw_text = data.get("resume_text") or ""

    # Generate a unique ID for this resume
    resume_id = str(uuid.uuid4())

    # Build and return our Resume model instance
    return Resume(
        id=resume_id,
        name=name,
        email=email,
        phone=phone,
        skills=skills,
        total_experience=total_experience,
        education=education,
        raw_text=raw_text,
    )
