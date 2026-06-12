"""Interview preparation agent with question generation and feedback."""

import json
import random
import re
from typing import Optional

from utils.llm import invoke_llm

FALLBACK_QUESTIONS = {
    "technical": [
        "Explain the difference between supervised and unsupervised learning.",
        "What is the time complexity of binary search?",
        "How does a REST API differ from GraphQL?",
        "Describe the MVC architecture pattern.",
        "What are Python decorators and how do you use them?",
        "Explain SQL JOIN types with examples.",
        "What is Docker and why is containerization useful?",
        "How do you handle missing data in a dataset?",
    ],
    "hr": [
        "Tell me about yourself.",
        "Why do you want to work at our company?",
        "What are your salary expectations?",
        "Where do you see yourself in 5 years?",
        "Why are you leaving your current role?",
        "What motivates you at work?",
    ],
    "behavioral": [
        "Describe a challenging project and how you handled it.",
        "Tell me about a time you worked in a team with conflicting opinions.",
        "Give an example of when you missed a deadline. What did you learn?",
        "Describe a situation where you had to learn something quickly.",
        "Tell me about a time you showed leadership.",
        "How do you handle constructive criticism?",
    ],
}


def generate_interview_questions(
    role: str,
    num_technical: int = 5,
    num_hr: int = 3,
    num_behavioral: int = 4,
    skills: list[str] | None = None,
) -> dict:
    """Generate interview questions using AI or fallback bank."""
    skills_str = ", ".join(skills[:15]) if skills else "general software skills"

    prompt = f"""Generate interview questions for the role: {role}
Relevant skills: {skills_str}

Return JSON with exactly these keys:
- technical: list of {num_technical} technical questions
- hr: list of {num_hr} HR/screening questions
- behavioral: list of {num_behavioral} behavioral (STAR format) questions

Make questions specific to the role. Return ONLY valid JSON."""

    ai_response = invoke_llm(
        prompt,
        system="You are an expert technical interviewer and HR professional.",
    )

    if ai_response:
        try:
            cleaned = re.sub(r"```json?\s*|\s*```", "", ai_response.strip())
            data = json.loads(cleaned)
            if all(k in data for k in ("technical", "hr", "behavioral")):
                return data
        except json.JSONDecodeError:
            pass

    return {
        "technical": random.sample(
            FALLBACK_QUESTIONS["technical"],
            min(num_technical, len(FALLBACK_QUESTIONS["technical"])),
        ),
        "hr": random.sample(
            FALLBACK_QUESTIONS["hr"],
            min(num_hr, len(FALLBACK_QUESTIONS["hr"])),
        ),
        "behavioral": random.sample(
            FALLBACK_QUESTIONS["behavioral"],
            min(num_behavioral, len(FALLBACK_QUESTIONS["behavioral"])),
        ),
    }


def evaluate_answer(
    question: str,
    answer: str,
    question_type: str = "behavioral",
    role: str = "",
) -> str:
    """Provide AI feedback on an interview answer."""
    if not answer.strip():
        return "Please provide an answer to receive feedback."

    prompt = f"""Evaluate this interview answer:

Role: {role or 'General'}
Question Type: {question_type}
Question: {question}
Candidate Answer: {answer}

Provide feedback covering:
1. Score (1-10)
2. Strengths
3. Areas for improvement
4. Improved sample answer (brief)

Be constructive and specific. Keep under 250 words."""

    feedback = invoke_llm(
        prompt,
        system="You are an interview coach helping candidates improve their answers.",
    )

    if feedback:
        return feedback

    return _fallback_feedback(answer)


def _fallback_feedback(answer: str) -> str:
    word_count = len(answer.split())
    if word_count < 20:
        return (
            "**Score: 4/10**\n\n"
            "Your answer is too brief. Expand with specific examples, "
            "metrics, and outcomes using the STAR method (Situation, Task, Action, Result)."
        )
    if word_count > 300:
        return (
            "**Score: 6/10**\n\n"
            "Good detail, but try to be more concise. Lead with the key outcome, "
            "then support with 2-3 specific points."
        )
    return (
        "**Score: 7/10**\n\n"
        "**Strengths:** Clear structure and relevant content.\n\n"
        "**Improvement:** Add quantifiable results (numbers, percentages) "
        "and tie your answer directly to the role requirements.\n\n"
        "Enable AI API keys for personalized detailed feedback."
    )


def generate_mock_interview_summary(
    role: str, questions: dict, answers: dict[str, str]
) -> str:
    """Generate overall mock interview summary."""
    answered = {k: v for k, v in answers.items() if v.strip()}
    if not answered:
        return "Complete at least one answer to get a summary."

    prompt = f"""Summarize this mock interview performance:

Role: {role}
Questions answered: {len(answered)}

Answers:
{json.dumps(answered, indent=2)[:2000]}

Provide:
- Overall readiness score (1-10)
- Key strengths demonstrated
- Priority areas to practice
- 3-day preparation plan

Keep under 300 words."""

    summary = invoke_llm(
        prompt,
        system="You are a senior interview coach providing final assessment.",
    )
    return summary or (
        f"You answered {len(answered)} questions for the {role} role. "
        "Practice more behavioral STAR-format answers and review technical fundamentals. "
        "Enable AI API keys for a detailed performance summary."
    )
