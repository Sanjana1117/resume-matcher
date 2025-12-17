# backend/app/services/matcher.py

from typing import List, Optional
from sentence_transformers import SentenceTransformer, util

from ..models import Resume, MatchResult
from app.services.parser import KNOWN_SKILLS
from app.models import Resume, ResumeComparisonResult

# Load embedding model once
model = SentenceTransformer("all-MiniLM-L6-v2")


def build_resume_text(resume: Resume) -> str:
    parts = []

    if resume.name:
        parts.append(resume.name)

    if resume.skills:
        parts.append("Skills: " + ", ".join(resume.skills))

    if resume.education:
        parts.append("Education: " + ", ".join(resume.education))

    if resume.raw_text:
        parts.append(resume.raw_text)

    return "\n".join(parts)


# ---------- SKILL-BASED EXPLANATION ----------

def extract_skills_from_jd(job_text: str) -> list[str]:
    job_text = job_text.lower()
    skills = []

    for skill in KNOWN_SKILLS:
        if skill in job_text:
            skills.append(skill.title())

    return sorted(set(skills))


def explain_skill_match(resume_skills: list[str], jd_skills: list[str]):
    resume_set = set(s.lower() for s in resume_skills)
    jd_set = set(s.lower() for s in jd_skills)

    matched = resume_set & jd_set
    missing = jd_set - resume_set
    extra = resume_set - jd_set

    score = int((len(matched) / max(len(jd_set), 1)) * 100)

    return {
        "skill_score": score,
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "extra_skills": sorted(extra),
    }
    
    
def compare_resumes(left: Resume, right: Resume) -> ResumeComparisonResult:
    left_skills = set(s.lower() for s in (left.skills or []))
    right_skills = set(s.lower() for s in (right.skills or []))

    common = sorted(left_skills & right_skills)
    left_only = sorted(left_skills - right_skills)
    right_only = sorted(right_skills - left_skills)

    exp_diff = None
    if left.total_experience is not None and right.total_experience is not None:
        exp_diff = round(left.total_experience - right.total_experience, 2)

    return ResumeComparisonResult(
        left_resume_id=left.id,
        right_resume_id=right.id,
        left_candidate_name=left.name,
        right_candidate_name=right.name,
        common_skills=common,
        left_only_skills=left_only,
        right_only_skills=right_only,
        experience_diff=exp_diff,
    )

# ---------- MAIN MATCH FUNCTION ----------

def compute_similarity(job: str, resumes: List[Resume]) -> List[MatchResult]:
    if not resumes:
        return []

    # JD processing
    jd_text = job
    jd_skills = extract_skills_from_jd(jd_text)

    # Embeddings
    jd_embedding = model.encode(jd_text, convert_to_tensor=True)
    resume_texts = [build_resume_text(r) for r in resumes]
    resume_embeddings = model.encode(resume_texts, convert_to_tensor=True)

    similarity_scores = util.cos_sim(jd_embedding, resume_embeddings)[0]

    results: List[MatchResult] = []

    for idx, resume in enumerate(resumes):
        semantic_score = float(similarity_scores[idx]) * 100
        explanation = explain_skill_match(resume.skills or [], jd_skills)

        results.append(
            MatchResult(
                resume_id=resume.id,
                candidate_name=resume.name,
                match_score=int(semantic_score),
                matched_skills=explanation["matched_skills"],
                missing_skills=explanation["missing_skills"],
                extra_skills=explanation["extra_skills"],
            )
        )

    results.sort(key=lambda r: r.match_score, reverse=True)
    return results
