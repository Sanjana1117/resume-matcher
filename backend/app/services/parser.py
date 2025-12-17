from pathlib import Path
import re
import uuid
from typing import List

import pdfplumber
from ..models import Resume

import pytesseract
from pdf2image import convert_from_path

# Point this to your installed Tesseract binary
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler\poppler-25.12.0\Library\bin"

# Regex
EMAIL_REGEX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_REGEX = re.compile(r"(\+?\d[\d \-\(\)]{7,}\d)")

# Tech skills dictionary
KNOWN_SKILLS = [
    "python", "java", "c++", "javascript", "node", "react",
    "sql", "mysql", "postgresql", "mongodb",
    "machine learning", "deep learning", "data science",
    "pandas", "numpy", "tensorflow", "pytorch", "scikit-learn",
    "html", "css", "django", "fastapi",
    "docker", "aws"
]


# ---------------- TEXT EXTRACTION ----------------

def extract_text_from_pdf(file_path: Path) -> str:
    text_chunks: List[str] = []
    with pdfplumber.open(str(file_path)) as pdf:
        for page in pdf.pages:
            text_chunks.append(page.extract_text() or "")
    return "\n".join(text_chunks)


def extract_text_with_ocr(file_path: Path) -> str:
    images = convert_from_path(str(file_path), poppler_path=POPPLER_PATH)
    texts = []
    for img in images:
        texts.append(pytesseract.image_to_string(img) or "")
    return "\n".join(texts)


# ---------------- BASIC FIELDS ----------------

def find_email(text: str) -> str | None:
    m = EMAIL_REGEX.search(text)
    return m.group(0) if m else None


def find_phone(text: str) -> str | None:
    for m in PHONE_REGEX.finditer(text):
        digits = "".join(ch for ch in m.group(0) if ch.isdigit())
        if len(digits) > 8:
            return m.group(0)
    return None


# =================================================
# ✅ FINAL STABLE NAME EXTRACTION
# =================================================

def find_name(lines: List[str]) -> str | None:
    SECTION_HEADERS = {
        "EDUCATION", "SKILLS", "KEY SKILLS", "PROJECTS",
        "WORK EXPERIENCE", "EXPERIENCE", "PROFILE",
        "SUMMARY", "CERTIFICATIONS", "ACHIEVEMENTS",
        "DECLARATION", "LANGUAGES", "TECHNICAL KNOWLEDGE"
    }

    INSTITUTE_KEYWORDS = {
        "UNIVERSITY", "COLLEGE", "INSTITUTE", "SCHOOL",
        "IST", "IIT", "NIT", "IIIT"
    }

    JOB_TITLES = {
        "INTERN", "ENGINEER", "DEVELOPER", "ANALYST",
        "MANAGER", "EXECUTIVE", "RESOURCE"
    }

    def normalize(line: str) -> str:
        line = EMAIL_REGEX.sub("", line)
        line = PHONE_REGEX.sub("", line)
        tokens = line.strip().split()

        # Handle spaced-letter names: S E L V A M
        if len(tokens) >= 4 and all(len(t) == 1 for t in tokens):
            return "".join(tokens)

        return " ".join(tokens)

    def is_valid_name(candidate: str) -> bool:
        words = candidate.split()

        if not (1 <= len(words) <= 5):
            return False
        if not candidate.isupper():
            return False
        if candidate in SECTION_HEADERS:
            return False

        for w in words:
            if not w.isalpha():
                return False
            if w in INSTITUTE_KEYWORDS:
                return False
            if w in JOB_TITLES:
                return False

        return True

    for line in lines:
        clean = normalize(line)
        if clean and is_valid_name(clean):
            return clean.title()

    return None


# =================================================
# ✅ FINAL STABLE SKILLS EXTRACTION
# =================================================

def find_skills(text: str, lines: List[str]) -> List[str]:
    """
    ATS-safe skill extraction.
    - Tech skills: dictionary-based (global)
    - Generic skills: ONLY from SKILLS section
    """

    skills = set()
    lower_text = text.lower()

    # ---------- 1️⃣ Dictionary-based (tech skills anywhere) ----------
    for skill in KNOWN_SKILLS:
        if skill in lower_text:
            skills.add(skill.title())

    # ---------- 2️⃣ Section-based (strict SKILLS block only) ----------
    in_skills = False

    START_HEADERS = {"SKILLS", "KEY SKILLS", "TECHNICAL SKILLS"}
    STOP_HEADERS = {
        "PROJECT EXPERIENCE", "PROJECTS",
        "WORK EXPERIENCE", "EXPERIENCE",
        "ACTIVITIES & ACHIEVEMENTS",
        "ACHIEVEMENTS",
        "HOBBIES",
        "CERTIFICATIONS",
        "EDUCATION",
        "PROFILE",
        "SUMMARY"
    }

    for line in lines:
        clean = line.strip()
        upper = clean.upper()

        # Enter SKILLS section
        if upper in START_HEADERS:
            in_skills = True
            continue

        # Exit SKILLS section
        if in_skills and upper in STOP_HEADERS:
            break

        if not in_skills:
            continue

        # Ignore empty / noisy lines
        if len(clean) < 2:
            continue

        # Ignore sentences (skills are short phrases)
        if len(clean.split()) > 6:
            continue

        # Split combined skills
        parts = re.split(r"[•,*|/°¢©]", clean)
        for p in parts:
            skill = p.strip()

            # Filter junk
            if not skill:
                continue
            if len(skill) > 40:
                continue
            if any(word.lower() in {
                "developed", "built", "with", "using", "based"
            } for word in skill.split()):
                continue

            skills.add(skill.title())

    return sorted(skills)

from datetime import datetime

def find_total_experience(text: str) -> float | None:
    """
    Extract approximate total experience in years.
    Handles:
    - from Apr 2023 to till date
    - Apr 2023 – Present
    - Line breaks between dates
    """

    MONTHS = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4,
        "may": 5, "jun": 6, "jul": 7, "aug": 8,
        "sep": 9, "oct": 10, "nov": 11, "dec": 12
    }

    # Normalize text (VERY IMPORTANT)
    normalized = re.sub(r"\s+", " ", text.lower())

    pattern = re.compile(
        r"(?:from\s+)?"
        r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{4})"
        r".{0,50}?"
        r"(present|till\s+date)",
        re.IGNORECASE
    )

    match = pattern.search(normalized)
    if not match:
        return None

    month_str, year_str, _ = match.groups()
    start_month = MONTHS[month_str.lower()]
    start_year = int(year_str)

    start_date = datetime(start_year, start_month, 1)
    now = datetime.now()

    diff_years = (now.year - start_date.year) + (now.month - start_date.month) / 12
    return round(diff_years, 1)


# ---------------- OTHER HELPERS ----------------

def find_education(lines: List[str]) -> List[str]:
    edu = []
    in_edu = False
    STOP_HEADERS = {
        "EXPERIENCE", "PROJECTS", "SKILLS",
        "CERTIFICATIONS", "PROFILE"
    }

    for line in lines:
        clean = line.strip()
        upper = clean.upper()

        if upper == "EDUCATION":
            in_edu = True
            continue

        if in_edu and upper in STOP_HEADERS:
            break

        if in_edu and clean:
            edu.append(clean)

    return edu

def extraction_confidence(resume):
    return {
        "name": "high" if resume.name else "low",
        "skills": (
            "high" if len(resume.skills) >= 6
            else "medium" if resume.skills
            else "low"
        ),
        "experience": "high" if resume.total_experience else "low",
        "ocr_used": "warning" in resume.raw_text.lower()
    }

def count_projects(text: str) -> int:
    lower = text.lower()
    if "projects" not in lower:
        return 0
    tail = lower.split("projects", 1)[1]
    return sum(1 for l in tail.splitlines() if l.strip())


def count_certifications(text: str) -> int:
    lower = text.lower()
    if "certifications" not in lower:
        return 0
    tail = lower.split("certifications", 1)[1]
    return sum(1 for l in tail.splitlines() if "certified" in l)


def find_top_achievement(text: str) -> str | None:
    for line in text.splitlines():
        if "hack" in line.lower() or "runner" in line.lower():
            return line.strip()
    return None


# ---------------- MAIN PARSER ----------------

def parse_resume_file(file_path: Path) -> Resume:
    if not str(file_path).lower().endswith(".pdf"):
        raise ValueError("Only PDF supported")

    raw_text = extract_text_from_pdf(file_path)
    if len(raw_text.strip()) < 50:
        raw_text = extract_text_with_ocr(file_path)

    lines = raw_text.splitlines()

    return Resume(
        id=str(uuid.uuid4()),
        name=find_name(lines),
        email=find_email(raw_text),
        phone=find_phone(raw_text),
        skills=find_skills(raw_text, lines),
        total_experience=find_total_experience(raw_text),
        education=find_education(lines),
        raw_text=raw_text,
        num_projects=count_projects(raw_text),
        num_certifications=count_certifications(raw_text),
        top_achievement=find_top_achievement(raw_text),
    )
