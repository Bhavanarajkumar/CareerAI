"""SQLite database setup and CRUD operations for CareerAI."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database.db"


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create all tables if they do not exist."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS Users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS Jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                external_id TEXT,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT,
                salary TEXT,
                apply_link TEXT,
                description TEXT,
                skills TEXT,
                source TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS SavedJobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                job_id INTEGER NOT NULL,
                match_score REAL,
                saved_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES Users(id),
                FOREIGN KEY (job_id) REFERENCES Jobs(id),
                UNIQUE(user_id, job_id)
            );

            CREATE TABLE IF NOT EXISTS ResumeAnalysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                ats_score REAL NOT NULL,
                analysis_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES Users(id)
            );

            CREATE TABLE IF NOT EXISTS InterviewHistory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                questions_json TEXT NOT NULL,
                feedback TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES Users(id)
            );

            CREATE TABLE IF NOT EXISTS SearchHistory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                query TEXT NOT NULL,
                location TEXT,
                results_count INTEGER,
                searched_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES Users(id)
            );
            """
        )


def _now() -> str:
    return datetime.utcnow().isoformat()


def create_user(username: str, email: str, password_hash: str) -> Optional[int]:
    with get_connection() as conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO Users (username, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
                (username, email, password_hash, _now()),
            )
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None


def get_user_by_username(username: str) -> Optional[dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM Users WHERE username = ?", (username,)
        ).fetchone()
        return dict(row) if row else None


def get_user_by_email(email: str) -> Optional[dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM Users WHERE email = ?", (email,)
        ).fetchone()
        return dict(row) if row else None


def save_job(job: dict) -> int:
    with get_connection() as conn:
        cursor = conn.cursor()
        existing = cursor.execute(
            "SELECT id FROM Jobs WHERE external_id = ? AND source = ?",
            (job.get("external_id"), job.get("source")),
        ).fetchone()
        if existing:
            return existing["id"]

        skills = job.get("skills")
        if isinstance(skills, list):
            skills = json.dumps(skills)

        cursor.execute(
            """
            INSERT INTO Jobs (external_id, title, company, location, salary,
                              apply_link, description, skills, source, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job.get("external_id"),
                job["title"],
                job["company"],
                job.get("location", "Remote"),
                job.get("salary", "Not specified"),
                job.get("apply_link", "#"),
                job.get("description", ""),
                skills or "[]",
                job.get("source", "sample"),
                _now(),
            ),
        )
        return cursor.lastrowid


def get_job_by_id(job_id: int) -> Optional[dict]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM Jobs WHERE id = ?", (job_id,)).fetchone()
        return dict(row) if row else None


def save_job_for_user(user_id: int, job_id: int, match_score: float = 0.0) -> bool:
    with get_connection() as conn:
        try:
            conn.execute(
                """
                INSERT INTO SavedJobs (user_id, job_id, match_score, saved_at)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, job_id, match_score, _now()),
            )
            return True
        except sqlite3.IntegrityError:
            return False


def get_saved_jobs(user_id: int) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT j.*, s.match_score, s.saved_at
            FROM SavedJobs s
            JOIN Jobs j ON s.job_id = j.id
            WHERE s.user_id = ?
            ORDER BY s.saved_at DESC
            """,
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def save_resume_analysis(
    user_id: int, filename: str, ats_score: float, analysis: dict
) -> int:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ResumeAnalysis (user_id, filename, ats_score, analysis_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, filename, ats_score, json.dumps(analysis), _now()),
        )
        return cursor.lastrowid


def get_resume_analyses(user_id: int, limit: int = 10) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM ResumeAnalysis
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        results = []
        for row in rows:
            item = dict(row)
            item["analysis"] = json.loads(item["analysis_json"])
            results.append(item)
        return results


def save_interview_history(
    user_id: int, role: str, questions: dict, feedback: str = ""
) -> int:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO InterviewHistory (user_id, role, questions_json, feedback, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, role, json.dumps(questions), feedback, _now()),
        )
        return cursor.lastrowid


def get_interview_history(user_id: int, limit: int = 10) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM InterviewHistory
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        results = []
        for row in rows:
            item = dict(row)
            item["questions"] = json.loads(item["questions_json"])
            results.append(item)
        return results


def log_search(user_id: int, query: str, location: str, results_count: int) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO SearchHistory (user_id, query, location, results_count, searched_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, query, location, results_count, _now()),
        )


def get_recent_searches(user_id: int, limit: int = 5) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM SearchHistory
            WHERE user_id = ?
            ORDER BY searched_at DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


def get_dashboard_stats(user_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        saved = conn.execute(
            "SELECT COUNT(*) as c FROM SavedJobs WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]
        analyses = conn.execute(
            "SELECT COUNT(*) as c, AVG(ats_score) as avg_score FROM ResumeAnalysis WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        searches = conn.execute(
            "SELECT COUNT(*) as c FROM SearchHistory WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]
        interviews = conn.execute(
            "SELECT COUNT(*) as c FROM InterviewHistory WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]
        return {
            "saved_jobs": saved,
            "resume_analyses": analyses["c"],
            "avg_ats_score": round(analyses["avg_score"] or 0, 1),
            "searches": searches,
            "interviews": interviews,
        }
