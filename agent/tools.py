import os
import json
import re
from urllib.parse import urlparse
from tavily import TavilyClient


def get_tavily_client():
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY not found in environment variables.")
    return TavilyClient(api_key=api_key)


def search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search the web using Tavily and return structured results."""
    client = get_tavily_client()
    try:
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=max_results,
            include_answer=True,
            include_raw_content=False
        )
        results = []
        for r in response.get("results", []):
            results.append({
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "domain": urlparse(r.get("url", "")).netloc.replace("www.", ""),
                "content": r.get("content", ""),
                "score": r.get("score", 0.0)
            })
        return results
    except Exception as e:
        return [{"title": "Search Error", "url": "", "domain": "", "content": str(e), "score": 0}]


def score_sources(results: list[dict]) -> list[dict]:
    """Score source credibility based on domain heuristics."""
    HIGH_CREDIBILITY = [
        ".gov", ".edu", "reuters.com", "apnews.com", "bbc.com", "nature.com",
        "sciencedirect.com", "pubmed.ncbi.nlm.nih.gov", "who.int", "un.org",
        "theguardian.com", "nytimes.com", "bloomberg.com", "economist.com",
        "wsj.com", "ft.com", "ieee.org", "acm.org", "springer.com", "arxiv.org",
        "thehindu.com", "livemint.com", "economictimes.com", "ndtv.com"
    ]
    MEDIUM_CREDIBILITY = [
        "wikipedia.org", "forbes.com", "techcrunch.com", "wired.com",
        "medium.com", "towardsdatascience.com", "analyticsvidhya.com",
        "github.com", "stackoverflow.com", "businessinsider.com"
    ]
    LOW_CREDIBILITY = [
        "reddit.com", "quora.com", "twitter.com", "facebook.com",
        "instagram.com", "pinterest.com", "tumblr.com"
    ]

    def get_score(domain: str) -> tuple[int, str]:
        domain_lower = domain.lower()
        for h in HIGH_CREDIBILITY:
            if h in domain_lower:
                return 90, "high"
        for m in MEDIUM_CREDIBILITY:
            if m in domain_lower:
                return 65, "medium"
        for l in LOW_CREDIBILITY:
            if l in domain_lower:
                return 25, "low"
        if domain_lower.endswith(".gov") or domain_lower.endswith(".edu"):
            return 92, "high"
        return 50, "medium"

    scored = []
    for r in results:
        score, tier = get_score(r.get("domain", ""))
        scored.append({**r, "credibility_score": score, "credibility_tier": tier})

    scored.sort(key=lambda x: x["credibility_score"], reverse=True)
    return scored


def format_results_for_llm(results: list[dict]) -> str:
    """Format search results into a clean string for LLM consumption."""
    formatted = []
    for i, r in enumerate(results, 1):
        formatted.append(
            f"[{i}] {r['title']}\n"
            f"    Source: {r['domain']} (credibility: {r.get('credibility_tier','unknown')})\n"
            f"    URL: {r['url']}\n"
            f"    Content: {r['content'][:500]}...\n"
        )
    return "\n".join(formatted)
