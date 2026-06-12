"""LLM factory supporting OpenAI and Gemini via LangChain."""

import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


def get_llm():
    """Return a LangChain chat model based on available API keys."""
    provider = os.getenv("LLM_PROVIDER", "").lower()

    google_key = os.getenv("GOOGLE_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    if provider == "openai" or (not google_key and openai_key):
        if not openai_key:
            return None
        try:
            from langchain_openai import ChatOpenAI
        except ImportError:
            return None

        return ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.3,
            api_key=openai_key,
        )

    if google_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
        except ImportError:
            return None

        return ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
            temperature=0.3,
            google_api_key=google_key,
        )

    if openai_key:
        try:
            from langchain_openai import ChatOpenAI
        except ImportError:
            return None

        return ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.3,
            api_key=openai_key,
        )

    return None


def _has_api_key() -> bool:
    return bool(os.getenv("GOOGLE_API_KEY") or os.getenv("OPENAI_API_KEY"))


def invoke_llm(prompt: str, system: str = "") -> Optional[str]:
    """Invoke LLM with optional system message. Returns None if unavailable."""
    llm = get_llm()
    if llm is None:
        return None
    try:
        from langchain_core.messages import HumanMessage, SystemMessage

        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))
        response = llm.invoke(messages)
        return response.content
    except Exception:
        return None


def llm_available() -> bool:
    if not _has_api_key():
        return False
    try:
        return get_llm() is not None
    except Exception:
        return False
