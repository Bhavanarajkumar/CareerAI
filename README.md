# CareerAI – Intelligent Job Search Assistant

An AI-powered job search platform built with **Python**, **Streamlit**, **LangChain**, and **OpenAI/Gemini** APIs. Designed for B.Tech AI & Data Science final-year projects.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red)
![LangChain](https://img.shields.io/badge/LangChain-0.3+-green)

## Features

| Module | Description |
|--------|-------------|
| **Job Search** | Search jobs by role, location, skills via Remotive/Adzuna APIs |
| **AI Job Matching** | Upload resume, extract skills, rank jobs by compatibility % |
| **ATS Resume Analyzer** | Score resume 0-100 with improvement suggestions |
| **Company Research** | Industry, culture, news, and interview tips via AI agent |
| **Career Guidance** | Role recommendations, certifications, learning roadmap |
| **Interview Prep** | Technical, HR, behavioral questions with AI feedback |
| **Dashboard** | Recent searches, saved jobs, ATS scores |
| **Authentication** | Secure registration/login with bcrypt hashing |

## Project Structure

```
CareerAI/
├── app.py                      # Main entry: auth + dashboard
├── requirements.txt
├── database.db                 # SQLite (auto-created)
├── .env.example
├── pages/
│   ├── Home.py                 # Overview + Career Guidance
│   ├── Job_Search.py
│   ├── Resume_Analyzer.py
│   ├── Company_Research.py
│   └── Interview_Preparation.py
├── agents/
│   ├── job_agent.py            # Job search & matching
│   ├── resume_agent.py         # ATS scoring
│   ├── company_agent.py        # Company research
│   └── interview_agent.py      # Interview Q&A
├── utils/
│   ├── database.py             # SQLite CRUD
│   ├── auth.py                 # Authentication
│   ├── parser.py               # Resume parsing
│   ├── llm.py                  # LangChain LLM factory
│   └── ui.py                   # Streamlit UI components
└── data/
    ├── sample_jobs.json
    ├── skills_database.json
    └── sample_resume.txt
```

## Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/yourusername/CareerAI.git
cd CareerAI
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
cp .env.example .env
```

Edit `.env`:

```env
GOOGLE_API_KEY=your_gemini_api_key
OPENAI_API_KEY=your_openai_api_key
LLM_PROVIDER=gemini

# Optional: Adzuna job search
ADZUNA_APP_ID=your_app_id
ADZUNA_APP_KEY=your_app_key
```

> **Note:** The app works without API keys using sample data and rule-based fallbacks. Add keys for full AI features.

### 3. Run the App

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

### 4. Test with Sample Data

- Use `data/sample_resume.txt` (save as PDF or upload as TXT) for resume testing
- Job search falls back to `data/sample_jobs.json` when APIs are unavailable

## Deployment on Streamlit Cloud

### Step 1: Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: CareerAI Job Search Assistant"
git branch -M main
git remote add origin https://github.com/yourusername/CareerAI.git
git push -u origin main
```

### Step 2: Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click **New app**
4. Select your repository: `CareerAI`
5. Set **Main file path:** `app.py`
6. Click **Advanced settings** → **Secrets** and add:

```toml
GOOGLE_API_KEY = "your_gemini_api_key"
OPENAI_API_KEY = "your_openai_api_key"
LLM_PROVIDER = "gemini"
ADZUNA_APP_ID = "optional"
ADZUNA_APP_KEY = "optional"
```

7. Click **Deploy**

### Step 3: Verify

- Register a new account on the deployed app
- Test Job Search, Resume Analyzer, and Interview Prep modules

## Database Schema

| Table | Purpose |
|-------|---------|
| `Users` | User accounts with bcrypt password hashes |
| `Jobs` | Cached job listings from APIs |
| `SavedJobs` | User bookmarked jobs with match scores |
| `ResumeAnalysis` | ATS scores and analysis history |
| `InterviewHistory` | Mock interview sessions |
| `SearchHistory` | Recent job search queries |

## Algorithms

### Job Matching (Jaccard Similarity)

```
match_score = (|resume_skills ∩ job_skills| / |resume_skills ∪ job_skills|) × 85 + title_bonus + 10
```

### ATS Scoring (Weighted Components)

| Component | Max Points |
|-----------|------------|
| Skills coverage | 25 |
| Keywords density | 15 |
| Section completeness | 20 |
| Contact information | 10 |
| Formatting quality | 15 |
| Resume length | 15 |
| **Total** | **100** |

## Tech Stack

- **Frontend:** Streamlit with custom CSS
- **Backend:** Python 3.10+
- **AI:** LangChain + Gemini/OpenAI
- **Database:** SQLite
- **PDF Parsing:** pdfplumber
- **Auth:** bcrypt
- **Charts:** Plotly

## API Keys

| Service | Purpose | Get Key |
|---------|---------|---------|
| Google Gemini | LLM for AI agents | [aistudio.google.com](https://aistudio.google.com) |
| OpenAI | Alternative LLM | [platform.openai.com](https://platform.openai.com) |
| Adzuna | Job search (optional) | [developer.adzuna.com](https://developer.adzuna.com) |

Remotive API is used by default (no key required).

## License

MIT License — free for academic and personal use.

## Author

B.Tech AI & Data Science Final Year Project
