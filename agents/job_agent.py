"""Job search, fetching, and AI matching agent."""

import json
import os
import re
from typing import Optional

import requests

from utils.database import save_job
from utils.llm import invoke_llm
from utils.parser import extract_skills, load_skills_database

SAMPLE_JOBS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "sample_jobs.json"
)


def load_sample_jobs() -> list[dict]:
    try:
        with open(SAMPLE_JOBS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def fetch_remotive_jobs(search: str = "", limit: int = 20) -> list[dict]:
    """Fetch remote jobs from Remotive public API."""
    try:
        url = "https://remotive.com/api/remote-jobs"
        params = {}
        if search:
            params["search"] = search
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        jobs = []
        for item in data.get("jobs", [])[:limit]:
            jobs.append(
                {
                    "external_id": str(item.get("id", "")),
                    "title": item.get("title", "Unknown"),
                    "company": item.get("company_name", "Unknown"),
                    "location": item.get("candidate_required_location", "Remote"),
                    "salary": item.get("salary", "Not specified") or "Not specified",
                    "apply_link": item.get("url", "#"),
                    "description": item.get("description", "")[:3000],
                    "skills": _extract_skills_from_description(item.get("description", "")),
                    "source": "remotive",
                }
            )
        return jobs
    except Exception:
        return []


def fetch_adzuna_jobs(
    role: str, location: str = "us", limit: int = 20
) -> list[dict]:
    """Fetch jobs from Adzuna API (requires API keys)."""
    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        return []

    try:
        country = "us" if not location else location.lower()[:2]
        url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
        params = {
            "app_id": app_id,
            "app_key": app_key,
            "results_per_page": limit,
            "what": role,
            "where": location if location else "",
        }
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        jobs = []
        for item in data.get("results", []):
            jobs.append(
                {
                    "external_id": str(item.get("id", "")),
                    "title": item.get("title", "Unknown"),
                    "company": item.get("company", {}).get("display_name", "Unknown"),
                    "location": item.get("location", {}).get("display_name", "Remote"),
                    "salary": _format_salary(item),
                    "apply_link": item.get("redirect_url", "#"),
                    "description": item.get("description", "")[:3000],
                    "skills": _extract_skills_from_description(
                        item.get("description", "")
                    ),
                    "source": "adzuna",
                }
            )
        return jobs
    except Exception:
        return []


def _format_salary(item: dict) -> str:
    min_s = item.get("salary_min")
    max_s = item.get("salary_max")
    if min_s and max_s:
        return f"${min_s:,.0f} - ${max_s:,.0f}"
    if min_s:
        return f"${min_s:,.0f}+"
    return "Not specified"


def _extract_skills_from_description(description: str) -> list[str]:
    return extract_skills(description, load_skills_database())


def search_jobs(
    role: str = "",
    location: str = "",
    skills: str = "",
    experience: str = "",
    limit: int = 20,
) -> list[dict]:
    """Search jobs from APIs with sample data fallback."""
    query = role or skills or "software engineer"
    jobs = fetch_adzuna_jobs(query, location, limit)
    if not jobs:
        jobs = fetch_remotive_jobs(query, limit)
    if not jobs:
        jobs = _filter_sample_jobs(role, location, skills, experience)

    for job in jobs:
        job["db_id"] = save_job(job)

    return jobs


def _filter_sample_jobs(
    role: str, location: str, skills: str, experience: str
) -> list[dict]:
    samples = load_sample_jobs()
    query_terms = " ".join([role, skills, experience]).lower().split()
    location = location.lower()

    scored = []
    for job in samples:
        score = 0
        text = f"{job['title']} {job['description']} {job.get('location', '')}".lower()
        for term in query_terms:
            if term and term in text:
                score += 1
        if location and location in job.get("location", "").lower():
            score += 2
        scored.append((score, job))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [job for _, job in scored[:20]]


def calculate_match_score(resume_skills: list[str], job: dict) -> float:
    """
    Calculate job-resume compatibility using weighted Jaccard similarity.

    Algorithm:
    1. Extract job skills from structured field or description
    2. Normalize skill names to lowercase
    3. Compute Jaccard: |intersection| / |union|
    4. Boost score if title keywords match resume skills
    5. Return percentage 0-100
    """
    job_skills = job.get("skills", [])
    if isinstance(job_skills, str):
        try:
            job_skills = json.loads(job_skills)
        except json.JSONDecodeError:
            job_skills = []

    if not job_skills:
        job_skills = _extract_skills_from_description(job.get("description", ""))

    resume_set = {s.lower().strip() for s in resume_skills}
    job_set = {s.lower().strip() for s in job_skills}

    if not resume_set and not job_set:
        return 50.0
    if not resume_set or not job_set:
        return 25.0

    intersection = resume_set & job_set
    union = resume_set | job_set
    jaccard = len(intersection) / len(union)

    title = job.get("title", "").lower()
    title_bonus = sum(0.05 for s in resume_set if s in title)
    score = min(100.0, (jaccard * 85) + (title_bonus * 100) + 10)
    return round(score, 1)


def rank_jobs_by_resume(resume_skills: list[str], jobs: list[dict]) -> list[dict]:
    """Rank jobs by match score descending."""
    ranked = []
    for job in jobs:
        score = calculate_match_score(resume_skills, job)
        job_copy = dict(job)
        job_copy["match_score"] = score
        ranked.append(job_copy)
    ranked.sort(key=lambda j: j["match_score"], reverse=True)
    return ranked


def ai_job_insights(job: dict, resume_skills: list[str]) -> Optional[str]:
    """Generate AI insights on job fit."""
    prompt = f"""Analyze this job for a candidate and provide brief insights (3-4 bullet points):

Job Title: {job.get('title')}
Company: {job.get('company')}
Description: {job.get('description', '')[:1500]}
Candidate Skills: {', '.join(resume_skills[:20])}
Match Score: {job.get('match_score', 'N/A')}%

Cover: key requirements, skill gaps, and application tips."""
    return invoke_llm(
        prompt,
        system="You are an expert career coach. Be concise and actionable.",
    )


def get_career_guidance(skills: list[str], experience_years: Optional[float] = None) -> dict:
    """Generate career guidance using AI or rule-based fallback."""
    exp_str = f"{experience_years} years" if experience_years else "entry-level"

    prompt = f"""Based on these skills: {', '.join(skills[:25])}
Experience level: {exp_str}

Provide career guidance in JSON format with these keys:
- suitable_roles (list of 5 job titles)
- certifications (list of 3-5 relevant certifications)
- learning_roadmap (list of 5 learning steps)
- salary_expectations (string with USD range)

Return ONLY valid JSON, no markdown."""

    ai_response = invoke_llm(
        prompt,
        system="You are a career advisor. Return only valid JSON.",
    )

    if ai_response:
        try:
            cleaned = re.sub(r"```json?\s*|\s*```", "", ai_response.strip())
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

    return _fallback_career_guidance(skills, experience_years)


def _fallback_career_guidance(
    skills: list[str], experience_years: Optional[float]
) -> dict:
    skills_lower = [s.lower() for s in skills]
    roles = ["Software Developer", "Data Analyst", "Technical Support Engineer"]

    if any(s in skills_lower for s in ["python", "machine learning", "tensorflow"]):
        roles = [
            "Machine Learning Engineer",
            "Data Scientist",
            "AI Engineer",
            "Python Developer",
            "Research Analyst",
        ]
    elif any(s in skills_lower for s in ["react", "javascript", "node.js"]):
        roles = [
            "Frontend Developer",
            "Full Stack Developer",
            "React Developer",
            "Web Developer",
            "UI Engineer",
        ]

    exp = experience_years or 0
    if exp >= 5:
        salary = "$90,000 - $150,000 USD"
    elif exp >= 2:
        salary = "$60,000 - $100,000 USD"
    else:
        salary = "$45,000 - $75,000 USD"

    return {
        "suitable_roles": roles,
        "certifications": [
            "AWS Certified Cloud Practitioner",
            "Google Data Analytics Certificate",
            "Microsoft Azure Fundamentals",
        ],
        "learning_roadmap": [
            "Strengthen core programming fundamentals",
            "Build 2-3 portfolio projects on GitHub",
            "Contribute to open-source projects",
            "Practice system design and DSA",
            "Obtain one industry certification",
        ],
        "salary_expectations": salary,
    }
