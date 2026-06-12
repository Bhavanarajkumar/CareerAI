"""Company research agent using AI and public data."""

import json
import re
from typing import Optional

import requests

from utils.llm import invoke_llm


def fetch_company_from_clearbit(company_name: str) -> dict:
    """Try Clearbit autocomplete (free, no key) for basic company info."""
    try:
        url = "https://autocomplete.clearbit.com/v1/companies/suggest"
        response = requests.get(url, params={"query": company_name}, timeout=10)
        response.raise_for_status()
        results = response.json()
        if results:
            top = results[0]
            return {
                "name": top.get("name", company_name),
                "domain": top.get("domain", ""),
                "website": f"https://{top.get('domain', '')}" if top.get("domain") else "",
                "logo": top.get("logo", ""),
            }
    except Exception:
        pass
    return {"name": company_name}


def research_company(company_name: str) -> dict:
    """Research company using AI with structured output."""
    basic = fetch_company_from_clearbit(company_name)

    prompt = f"""Research the company "{company_name}" and provide information in JSON format:

{{
  "company_name": "{company_name}",
  "industry": "primary industry",
  "company_size": "employee range estimate",
  "headquarters": "city, country",
  "website": "official website URL",
  "founded": "year or Unknown",
  "description": "2-3 sentence company overview",
  "recent_news_summary": "brief summary of recent news or developments (3-4 sentences)",
  "culture_overview": "work culture, values, and employee experience (3-4 sentences)",
  "tech_stack": ["list", "of", "common", "technologies"],
  "interview_tips": ["tip1", "tip2", "tip3"]
}}

Return ONLY valid JSON. If uncertain, provide reasonable estimates based on public knowledge."""

    ai_response = invoke_llm(
        prompt,
        system="You are a corporate research analyst. Provide accurate, helpful company insights.",
    )

    if ai_response:
        try:
            cleaned = re.sub(r"```json?\s*|\s*```", "", ai_response.strip())
            data = json.loads(cleaned)
            if basic.get("website") and not data.get("website"):
                data["website"] = basic["website"]
            if basic.get("logo"):
                data["logo"] = basic["logo"]
            return data
        except json.JSONDecodeError:
            pass

    return _fallback_company_info(company_name, basic)


def _fallback_company_info(company_name: str, basic: dict) -> dict:
    return {
        "company_name": company_name,
        "industry": "Technology / Software",
        "company_size": "1,000 - 10,000 employees (estimated)",
        "headquarters": "United States",
        "website": basic.get("website", f"https://www.google.com/search?q={company_name.replace(' ', '+')}"),
        "founded": "Unknown",
        "description": f"{company_name} is a company in the technology sector. "
        "Enable AI features with GOOGLE_API_KEY or OPENAI_API_KEY for detailed research.",
        "recent_news_summary": "Configure an LLM API key to fetch AI-generated recent news summaries.",
        "culture_overview": "Company culture information requires AI analysis. "
        "Add your API key in .env for detailed insights.",
        "tech_stack": ["Python", "JavaScript", "Cloud Services", "Agile"],
        "interview_tips": [
            "Research the company's products and recent announcements",
            "Prepare STAR-format answers for behavioral questions",
            "Review common technical skills for the role",
        ],
        "logo": basic.get("logo", ""),
    }
