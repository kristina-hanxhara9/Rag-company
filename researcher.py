"""
Company researcher: given a company name or website, gathers public info
and feeds it into the RAG classifier.
"""

import re
import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS

from rag_engine import classify

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def _is_url(text: str) -> bool:
    return bool(re.match(r"https?://", text)) or "." in text and " " not in text


def _scrape_website(url: str, max_chars: int = 3000) -> str:
    if not url.startswith("http"):
        url = "https://" + url
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
        return text[:max_chars]
    except Exception as e:
        return f"(could not scrape {url}: {e})"


def _web_search(query: str, max_results: int = 5) -> str:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        snippets = []
        for r in results:
            snippets.append(f"- {r.get('title', '')}: {r.get('body', '')}")
        return "\n".join(snippets) if snippets else "(no search results)"
    except Exception as e:
        return f"(search failed: {e})"


def research_company(company_input: str) -> str:
    """Gather public info about a company from web search + optional scrape."""
    parts = []

    # If user gave a URL, scrape it
    if _is_url(company_input):
        parts.append(f"Website content for {company_input}:\n"
                      + _scrape_website(company_input))
        search_query = company_input.replace("https://", "").replace("http://", "").split("/")[0]
    else:
        search_query = company_input

    # Always do a web search
    parts.append(f"Web search results for '{search_query}':\n"
                  + _web_search(f"{search_query} company what do they do"))

    return "\n\n".join(parts)


def classify_company(company_input: str) -> dict:
    """Full pipeline: research a company, then classify via RAG."""
    research = research_company(company_input)
    question = (
        f"Based on the following research about '{company_input}', classify "
        f"this company into the appropriate channel type.\n\n"
        f"--- COMPANY RESEARCH ---\n{research}\n--- END RESEARCH ---"
    )
    return classify(question)
