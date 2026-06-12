# CareerAI – Project Report

**Project Title:** CareerAI – Intelligent Job Search Assistant  
**Domain:** Artificial Intelligence & Data Science  
**Tech Stack:** Python, Streamlit, LangChain, SQLite, OpenAI/Gemini  
**Project Type:** Final Year B.Tech Project  

---

## Abstract

CareerAI is an AI-powered intelligent job search assistant that helps users discover relevant job opportunities, analyze resumes for Applicant Tracking System (ATS) compatibility, research companies, and prepare for interviews. The system integrates multiple LangChain-based AI agents with a Streamlit web interface, SQLite database, and public job APIs. By combining natural language processing, skill extraction, and similarity-based matching algorithms, CareerAI provides personalized career guidance and actionable recommendations. The platform addresses the growing need for automated career support tools in competitive job markets, particularly for students and early-career professionals in AI and Data Science domains.

---

## 1. Introduction

The modern job search process is fragmented across multiple platforms, requiring candidates to manually match their skills to job requirements, optimize resumes for automated screening systems, and prepare extensively for interviews. Traditional job portals lack intelligent matching and personalized guidance.

CareerAI addresses these challenges by providing a unified, AI-driven platform that:

- Aggregates jobs from public APIs (Remotive, Adzuna)
- Extracts skills from uploaded resumes using NLP techniques
- Calculates job-resume compatibility scores
- Scores resumes against ATS criteria
- Generates company research reports using LLMs
- Creates role-specific interview questions with AI feedback

The application is designed as a beginner-friendly, deployable web application suitable for academic demonstration and real-world usage.

---

## 2. Objectives

### Primary Objectives

1. Develop an AI agent system using LangChain for job search, resume analysis, company research, and interview preparation
2. Implement secure user authentication with password hashing
3. Build a modern, responsive Streamlit UI with dashboard analytics
4. Create algorithms for job matching and ATS resume scoring
5. Integrate public job APIs with fallback sample data

### Secondary Objectives

1. Support both OpenAI and Google Gemini LLM providers
2. Persist user data (saved jobs, analyses, search history) in SQLite
3. Deploy on Streamlit Cloud for public accessibility
4. Provide comprehensive documentation for academic submission

---

## 3. System Architecture

```mermaid
flowchart TB
    subgraph Frontend["Streamlit Frontend"]
        APP[app.py - Auth & Dashboard]
        P1[Job Search]
        P2[Resume Analyzer]
        P3[Company Research]
        P4[Interview Prep]
        P5[Home - Career Guide]
    end

    subgraph Agents["LangChain AI Agents"]
        JA[job_agent.py]
        RA[resume_agent.py]
        CA[company_agent.py]
        IA[interview_agent.py]
    end

    subgraph Utils["Utilities"]
        DB[(SQLite database.db)]
        AUTH[auth.py - bcrypt]
        PARSER[parser.py - PDF]
        LLM[llm.py - Gemini/OpenAI]
    end

    subgraph External["External Services"]
        REM[Remotive API]
        ADZ[Adzuna API]
        GEM[Gemini API]
        OAI[OpenAI API]
    end

    APP --> AUTH
    APP --> DB
    P1 --> JA
    P2 --> RA
    P3 --> CA
    P4 --> IA
    JA --> LLM
    RA --> LLM
    CA --> LLM
    IA --> LLM
    JA --> REM
    JA --> ADZ
    LLM --> GEM
    LLM --> OAI
    P2 --> PARSER
    AUTH --> DB
    JA --> DB
    RA --> DB
    IA --> DB
```

### Architecture Layers

| Layer | Components | Responsibility |
|-------|------------|----------------|
| Presentation | Streamlit pages, custom CSS | User interaction, visualization |
| Application | app.py, agents | Business logic, AI orchestration |
| Data Access | database.py, auth.py | Persistence, security |
| External | Job APIs, LLM APIs | Data fetching, AI inference |

---

## 4. Modules

### 4.1 Job Search Module

- **Input:** Role, location, skills, experience level
- **Process:** Fetches from Adzuna API (if configured) or Remotive API; falls back to sample JSON data
- **Output:** Job listings with title, company, location, salary, apply link, description
- **File:** `pages/Job_Search.py`, `agents/job_agent.py`

### 4.2 AI Job Matching

- **Input:** Uploaded resume PDF + job listings
- **Process:** Extract skills via keyword matching against skills database; compute Jaccard similarity
- **Output:** Match percentage per job, ranked list
- **Algorithm:** Weighted Jaccard + title keyword bonus

### 4.3 ATS Resume Analyzer

- **Input:** PDF/TXT resume
- **Process:** Parse text, detect sections, extract skills/keywords, compute weighted ATS score
- **Output:** Score /100, breakdown chart, suggestions, optional AI feedback
- **File:** `pages/Resume_Analyzer.py`, `agents/resume_agent.py`

### 4.4 Company Research Agent

- **Input:** Company name
- **Process:** Clearbit autocomplete + LangChain LLM research prompt
- **Output:** Industry, size, HQ, website, news summary, culture overview, interview tips
- **File:** `pages/Company_Research.py`, `agents/company_agent.py`

### 4.5 AI Career Guidance

- **Input:** Skills (from resume or manual entry), experience years
- **Process:** LLM generates structured JSON recommendations
- **Output:** Suitable roles, certifications, learning roadmap, salary expectations
- **File:** `pages/Home.py`, `agents/job_agent.py`

### 4.6 Interview Preparation Agent

- **Input:** Target role, optional skills
- **Process:** Generate technical/HR/behavioral questions; evaluate answers with LLM
- **Output:** Question bank, per-answer feedback, mock interview summary
- **File:** `pages/Interview_Preparation.py`, `agents/interview_agent.py`

### 4.7 Dashboard & Authentication

- **Auth:** bcrypt password hashing, session-based login
- **Dashboard:** Saved jobs, ATS history, search history, quick navigation
- **File:** `app.py`, `utils/auth.py`, `utils/database.py`

---

## 5. Algorithms Used

### 5.1 Skill Extraction Algorithm

```
FOR each skill IN skills_database:
    IF skill matches word boundary in resume_text (case-insensitive):
        ADD skill to extracted_skills
RETURN sorted unique skills
```

Uses regex word-boundary matching against a curated database of 100+ technical and soft skills.

### 5.2 Job Matching Algorithm (Jaccard Similarity)

```
resume_set = normalize(resume_skills)
job_set = normalize(job_skills OR extract_from_description)

intersection = resume_set ∩ job_set
union = resume_set ∪ job_set

jaccard = |intersection| / |union|
title_bonus = count(resume_skills appearing in job_title) × 0.05

match_score = min(100, jaccard × 85 + title_bonus × 100 + 10)
```

### 5.3 ATS Scoring Algorithm

| Component | Formula | Max |
|-----------|---------|-----|
| Skills | min(25, skill_count × 2.5) | 25 |
| Keywords | min(15, keyword_count × 0.75) | 15 |
| Sections | (critical_sections_found / 4) × 20 | 20 |
| Contact | email(5) + phone(5) | 10 |
| Formatting | 15 - penalties for special chars/tabs | 15 |
| Length | 15 if 300-800 words, scaled otherwise | 15 |

**Total ATS Score = sum of all components (capped at 100)**

### 5.4 LangChain Agent Pattern

Each agent follows a consistent pattern:

1. Accept structured input (job, resume, company name, role)
2. Attempt LLM invocation via `invoke_llm()` with domain-specific system prompt
3. Parse JSON response or return rule-based fallback
4. Persist results to SQLite where applicable

---

## 6. Database Design

### Entity-Relationship Overview

```
Users (1) ──── (N) SavedJobs (N) ──── (1) Jobs
Users (1) ──── (N) ResumeAnalysis
Users (1) ──── (N) InterviewHistory
Users (1) ──── (N) SearchHistory
```

### Tables

**Users:** id, username, email, password_hash, created_at  
**Jobs:** id, external_id, title, company, location, salary, apply_link, description, skills, source  
**SavedJobs:** id, user_id, job_id, match_score, saved_at  
**ResumeAnalysis:** id, user_id, filename, ats_score, analysis_json, created_at  
**InterviewHistory:** id, user_id, role, questions_json, feedback, created_at  
**SearchHistory:** id, user_id, query, location, results_count, searched_at  

---

## 7. Results

### Functional Results

| Feature | Status | Notes |
|---------|--------|-------|
| User Registration/Login | ✅ Working | bcrypt hashing |
| Job Search (API) | ✅ Working | Remotive + Adzuna + fallback |
| Resume PDF Parsing | ✅ Working | pdfplumber extraction |
| Skill Extraction | ✅ Working | 100+ skill database |
| Job Matching | ✅ Working | Jaccard similarity ranking |
| ATS Scoring | ✅ Working | 6-component weighted score |
| Company Research | ✅ Working | AI + Clearbit + fallback |
| Interview Questions | ✅ Working | AI + question bank fallback |
| Dashboard Analytics | ✅ Working | SQLite aggregation |
| Streamlit Cloud Deploy | ✅ Ready | Documented in README |

### Sample ATS Score (sample_resume.txt)

Expected score range: **75-85/100** — strong skills section, contact info, education, experience, and appropriate length.

### Sample Job Match

Resume with Python, ML, TensorFlow, Streamlit, LangChain skills should match **Machine Learning Engineer** and **AI/ML Intern** sample jobs at 70%+ compatibility.

---

## 8. Future Scope

1. **LinkedIn Integration** — Import profile data and apply via LinkedIn API
2. **Email Alerts** — Notify users of new matching jobs
3. **Multi-language Support** — Hindi and regional language interfaces
4. **Advanced NLP** — Use spaCy/NER for better skill and entity extraction
5. **Cover Letter Generator** — AI-generated tailored cover letters per job
6. **Video Interview Practice** — Webcam-based mock interviews with speech analysis
7. **PostgreSQL Migration** — Scale database for production deployments
8. **Mobile App** — React Native or Flutter companion app
9. **Collaborative Features** — Share resumes with mentors for feedback
10. **Fine-tuned Models** — Domain-specific LLM fine-tuning for career advice

---

## 9. Conclusion

CareerAI successfully demonstrates the integration of modern AI technologies — LangChain agents, large language models, and NLP-based resume parsing — into a practical, user-friendly job search platform. The system provides measurable value through quantified job match scores and ATS ratings, while offering qualitative guidance through AI-generated career recommendations and interview feedback.

The modular architecture (agents, utils, pages) ensures maintainability and extensibility. SQLite provides lightweight persistence suitable for academic projects and small-scale deployment. Streamlit enables rapid UI development with professional styling.

CareerAI serves as a comprehensive final-year project showcasing skills in full-stack Python development, AI agent design, database management, API integration, and cloud deployment — aligned with B.Tech AI & Data Science curriculum requirements.

---

## References

1. Streamlit Documentation — https://docs.streamlit.io  
2. LangChain Documentation — https://python.langchain.com  
3. Google Gemini API — https://ai.google.dev  
4. OpenAI API — https://platform.openai.com/docs  
5. Remotive Job API — https://remotive.com/remote-jobs/api  
6. Adzuna Job API — https://developer.adzuna.com  
7. pdfplumber — https://github.com/jsvine/pdfplumber  
8. bcrypt — https://github.com/pyca/bcrypt  

---

*Submitted as part of B.Tech Final Year Project — AI & Data Science*
