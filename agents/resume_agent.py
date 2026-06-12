"""ATS resume analyzer agent with scoring algorithm."""

import json
import re
from typing import Optional

from utils.llm import invoke_llm
from utils.parser import COMMON_SECTIONS, detect_sections, extract_skills


def calculate_ats_score(parsed: dict) -> dict:
    """
    ATS scoring algorithm (0-100).

    Components:
    - Skills coverage (25 pts): >=10 skills = full, scaled below
    - Keywords density (15 pts): meaningful keyword count
    - Section completeness (20 pts): required sections present
    - Contact info (10 pts): email + phone
    - Formatting (15 pts): word count, no excessive special chars
    - Length (15 pts): optimal 300-800 words
    """
    scores = {}
    text = parsed.get("text", "")
    skills = parsed.get("skills", [])
    keywords = parsed.get("keywords", [])
    sections = parsed.get("sections", {})

    # Skills (25)
    skill_count = len(skills)
    scores["skills"] = min(25, skill_count * 2.5)

    # Keywords (15)
    scores["keywords"] = min(15, len(keywords) * 0.75)

    # Sections (20) — experience, education, skills are critical
    critical = ["experience", "work experience", "education", "skills"]
    section_hits = sum(1 for s in critical if sections.get(s, False))
    scores["sections"] = (section_hits / len(critical)) * 20

    # Contact (10)
    contact = 0
    if parsed.get("has_email"):
        contact += 5
    if parsed.get("has_phone"):
        contact += 5
    scores["contact"] = contact

    # Formatting (15)
    special_ratio = len(re.findall(r"[^\w\s.,\-@/+()]", text)) / max(len(text), 1)
    format_score = 15
    if special_ratio > 0.05:
        format_score -= 5
    if len(re.findall(r"\t", text)) > 5:
        format_score -= 3
    scores["formatting"] = max(0, format_score)

    # Length (15)
    word_count = parsed.get("word_count", 0)
    if 300 <= word_count <= 800:
        scores["length"] = 15
    elif 200 <= word_count < 300 or 800 < word_count <= 1000:
        scores["length"] = 10
    elif word_count > 0:
        scores["length"] = 5
    else:
        scores["length"] = 0

    total = round(sum(scores.values()), 1)
    total = min(100, max(0, total))

    missing_sections = [
        s for s in ["experience", "education", "skills", "summary"]
        if not sections.get(s, False) and not sections.get(s.replace(" ", " "), False)
    ]

    suggestions = _generate_suggestions(parsed, scores, missing_sections, total)

    return {
        "total_score": total,
        "breakdown": scores,
        "skills_found": skills,
        "keywords_found": keywords[:20],
        "missing_sections": missing_sections,
        "suggestions": suggestions,
        "word_count": word_count,
    }


def _generate_suggestions(
    parsed: dict, scores: dict, missing: list, total: float
) -> list[str]:
    suggestions = []
    if not parsed.get("has_email"):
        suggestions.append("Add a professional email address at the top of your resume.")
    if not parsed.get("has_phone"):
        suggestions.append("Include a contact phone number for recruiters.")
    if len(parsed.get("skills", [])) < 8:
        suggestions.append(
            "Add more relevant technical and soft skills aligned with target roles."
        )
    if missing:
        suggestions.append(
            f"Add missing sections: {', '.join(missing)}."
        )
    if parsed.get("word_count", 0) < 250:
        suggestions.append("Resume is too short. Expand experience descriptions with quantifiable achievements.")
    if parsed.get("word_count", 0) > 900:
        suggestions.append("Resume may be too long. Aim for 1-2 pages (300-800 words).")
    if scores.get("formatting", 15) < 12:
        suggestions.append("Simplify formatting — avoid tables, text boxes, and unusual characters for ATS compatibility.")
    if total < 60:
        suggestions.append("Tailor your resume keywords to match specific job descriptions.")
    if total >= 80:
        suggestions.append("Strong ATS profile! Customize for each application with role-specific keywords.")
    return suggestions


def ai_ats_analysis(parsed: dict, ats_result: dict) -> Optional[str]:
    """Enhanced AI analysis of resume."""
    prompt = f"""Analyze this resume for ATS optimization:

Skills found: {', '.join(parsed.get('skills', [])[:20])}
ATS Score: {ats_result['total_score']}/100
Missing sections: {', '.join(ats_result.get('missing_sections', [])) or 'None'}
Word count: {parsed.get('word_count', 0)}

Resume excerpt:
{parsed.get('text', '')[:2000]}

Provide:
1. Top 3 strengths
2. Top 3 improvements
3. Recommended keywords to add

Keep response under 300 words."""

    return invoke_llm(
        prompt,
        system="You are an ATS optimization expert and professional resume writer.",
    )


def full_resume_analysis(parsed: dict) -> dict:
    """Run complete ATS analysis with optional AI enhancement."""
    ats_result = calculate_ats_score(parsed)
    ai_feedback = ai_ats_analysis(parsed, ats_result)
    if ai_feedback:
        ats_result["ai_feedback"] = ai_feedback
    return ats_result
