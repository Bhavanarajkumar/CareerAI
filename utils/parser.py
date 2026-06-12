"""Resume parsing and skill extraction utilities."""

import json
import re
from pathlib import Path
from typing import Optional

import pdfplumber

BASE_DIR = Path(__file__).resolve().parent.parent
SKILLS_FILE = BASE_DIR / "data" / "skills_database.json"

COMMON_SECTIONS = [
    "summary",
    "objective",
    "experience",
    "work experience",
    "education",
    "skills",
    "projects",
    "certifications",
    "achievements",
    "contact",
]


def load_skills_database() -> list[str]:
    if SKILLS_FILE.exists():
        with open(SKILLS_FILE, encoding="utf-8") as f:
            data = json.load(f)
            return data.get("skills", [])
    return _default_skills()


def _default_skills() -> list[str]:
    return [
        "python", "java", "javascript", "typescript", "react", "angular", "vue",
        "node.js", "django", "flask", "fastapi", "spring", "sql", "mysql",
        "postgresql", "mongodb", "redis", "aws", "azure", "gcp", "docker",
        "kubernetes", "git", "ci/cd", "machine learning", "deep learning",
        "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "nlp",
        "computer vision", "data analysis", "data science", "power bi",
        "tableau", "excel", "html", "css", "rest api", "graphql", "microservices",
        "agile", "scrum", "linux", "bash", "c++", "c#", ".net", "php", "ruby",
        "go", "rust", "swift", "kotlin", "android", "ios", "streamlit",
        "langchain", "openai", "llm", "generative ai", "etl", "spark", "hadoop",
        "communication", "leadership", "problem solving", "teamwork",
    ]


def extract_text_from_pdf(file_path: str | Path) -> str:
    text_parts = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def extract_text_from_upload(uploaded_file) -> str:
    """Extract text from Streamlit uploaded file (PDF)."""
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix == ".pdf":
        import tempfile

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name
        try:
            return extract_text_from_pdf(tmp_path)
        finally:
            Path(tmp_path).unlink(missing_ok=True)
    elif suffix in (".txt",):
        return uploaded_file.getvalue().decode("utf-8", errors="ignore")
    return ""


def extract_skills(text: str, skills_db: Optional[list[str]] = None) -> list[str]:
    """Extract skills from resume text using keyword matching."""
    if not text:
        return []
    skills_db = skills_db or load_skills_database()
    text_lower = text.lower()
    found = []
    for skill in skills_db:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(set(found), key=str.lower)


def extract_keywords(text: str, top_n: int = 30) -> list[str]:
    """Extract frequent meaningful words as keywords."""
    stopwords = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "as", "is", "was", "are", "were", "be",
        "been", "being", "have", "has", "had", "do", "does", "did", "will",
        "would", "could", "should", "may", "might", "must", "shall", "can",
        "this", "that", "these", "those", "i", "you", "he", "she", "it", "we",
        "they", "my", "your", "our", "their", "me", "him", "her", "us", "them",
    }
    words = re.findall(r"[a-zA-Z]{3,}", text.lower())
    freq: dict[str, int] = {}
    for word in words:
        if word not in stopwords:
            freq[word] = freq.get(word, 0) + 1
    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w for w, _ in sorted_words[:top_n]]


def detect_sections(text: str) -> dict[str, bool]:
    """Detect presence of standard resume sections."""
    text_lower = text.lower()
    return {section: section in text_lower for section in COMMON_SECTIONS}


def extract_experience_years(text: str) -> Optional[float]:
    """Estimate years of experience from resume text."""
    patterns = [
        r"(\d+)\+?\s*years?\s*(?:of\s*)?experience",
        r"experience\s*[:\-]?\s*(\d+)\+?\s*years?",
    ]
    years = []
    for pattern in patterns:
        matches = re.findall(pattern, text.lower())
        years.extend(int(m) for m in matches)
    return max(years) if years else None


def parse_resume(uploaded_file) -> dict:
    """Full resume parse returning structured data."""
    text = extract_text_from_upload(uploaded_file)
    skills = extract_skills(text)
    keywords = extract_keywords(text)
    sections = detect_sections(text)
    experience = extract_experience_years(text)

    word_count = len(text.split())
    has_email = bool(re.search(r"[\w.-]+@[\w.-]+\.\w+", text))
    has_phone = bool(re.search(r"[\d\s\-+()]{10,}", text))

    return {
        "text": text,
        "skills": skills,
        "keywords": keywords,
        "sections": sections,
        "experience_years": experience,
        "word_count": word_count,
        "has_email": has_email,
        "has_phone": has_phone,
        "filename": uploaded_file.name,
    }
