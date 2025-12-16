# backend/app/services/matcher.py

"""
Matching logic: convert resumes and job descriptions to embeddings
and compute similarity scores using Sentence Transformers.
"""

from typing import List

from sentence_transformers import SentenceTransformer, util  # embeddings + cosine similarity[web:47][web:60]
from ..models import Resume, MatchResult, JobDescription


# Load the Sentence Transformers model once when this module is imported.[web:47][web:60][web:56]
# "all-MiniLM-L6-v2" is a small, fast model suitable for semantic similarity tasks.
model = SentenceTransformer("all-MiniLM-L6-v2")


def build_resume_text(resume: Resume) -> str:
    """
    Build a single text string representing the resume for embedding.

    Combines name, skills, education, and raw text.
    """
    parts = []

    if resume.name:
        parts.append(resume.name)

    if resume.skills:
        parts.append("Skills: " + ", ".join(resume.skills))

    if resume.education:
        parts.append("Education: " + ", ".join(resume.education))

    if resume.raw_text:
        parts.append(resume.raw_text)

    # Join all parts with newlines to form the final text.
    return "\n".join(parts)


def build_job_text(job: JobDescription) -> str:
    """
    Build a text representation of the job description for embedding.
    """
    title_part = job.title or ""
    return title_part + "\n" + job.description

def match_resume_to_jd(resume_skills: list[str], jd_skills: list[str]):
    resume_set = set(s.lower() for s in resume_skills)
    jd_set = set(s.lower() for s in jd_skills)

    matched = resume_set & jd_set
    missing = jd_set - resume_set
    extra = resume_set - jd_set

    score = int((len(matched) / max(len(jd_set), 1)) * 100)

    return {
        "match_score": score,
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "extra_skills": sorted(extra),
    }


def compute_similarity(job: JobDescription, resumes: List[Resume]) -> List[MatchResult]:
    """
    Compute similarity scores between the given job description and a list of resumes.

    Returns a list of MatchResult sorted by score (highest first).
    """
    if not resumes:
        return []

    # Convert job description to a single text string
    jd_text = build_job_text(job)

    # Encode job description and resume texts to embeddings.[web:47][web:60]
    jd_embedding = model.encode(jd_text, convert_to_tensor=True)
    resume_texts = [build_resume_text(r) for r in resumes]
    resume_embeddings = model.encode(resume_texts, convert_to_tensor=True)

    # Compute cosine similarity between JD and each resume.[web:47][web:56]
    similarity_scores = util.cos_sim(jd_embedding, resume_embeddings)[0]  # shape: (num_resumes,)

    results: List[MatchResult] = []
    for idx, resume in enumerate(resumes):
        score = float(similarity_scores[idx])

        # For now, just take the first few skills as "top skills" to highlight.
        top_skills = resume.skills[:5] if resume.skills else []

        results.append(
            MatchResult(
                resume_id=resume.id,
                name=resume.name,
                email=resume.email,
                score=score,
                top_skills=top_skills,
            )
        )

    # Sort results by score in descending order
    results.sort(key=lambda r: r.score, reverse=True)
    return results
