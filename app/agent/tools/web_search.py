from typing import Any

import httpx
from duckduckgo_search import DDGS
from duckduckgo_search.exceptions import DuckDuckGoSearchException

from app.integrations.zero_search import ZeroSearchError, zero_search

WEB_SEARCH_TOOL = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "Search the live web for real-time or very specific "
        "information not covered by the retrieved reference material. Only "
        "call this if the reference material already provided is genuinely "
        "insufficient — do not call it reflexively on every run.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query."}
            },
            "required": ["query"],
        },
    },
}


def _duckduckgo(query: str, max_results: int) -> list[dict[str, Any]]:
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=max_results))
    return [{"title": r.get("title"), "snippet": r.get("body"), "url": r.get("href")} for r in results]


def _wikipedia(query: str, max_results: int) -> list[dict[str, Any]]:
    """Reliable, key-less, real live-web fallback when DuckDuckGo is
    rate-limiting (seen consistently from this environment during testing —
    both its html and lite backends 202'd). Not as fresh as a full search
    engine, but it's a genuine outbound web call, not a mock."""
    headers = {"User-Agent": "ai-game-coach-hackathon/0.1 (contact: demo@example.com)"}
    with httpx.Client(timeout=10.0, headers=headers) as client:
        response = client.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": query,
                "format": "json",
                "srlimit": max_results,
            },
        )
        response.raise_for_status()
        hits = response.json().get("query", {}).get("search", [])
    return [
        {
            "title": h.get("title"),
            "snippet": h.get("snippet", "").replace('<span class="searchmatch">', "").replace("</span>", ""),
            "url": f"https://en.wikipedia.org/wiki/{h.get('title', '').replace(' ', '_')}",
        }
        for h in hits
    ]


def web_search(query: str, max_results: int = 3) -> list[dict[str, Any]] | dict[str, str]:
    """Tries Zero.xyz's capability index first (real sponsor integration —
    ZeroClient.search() needs no wallet/credentials, so this never risks a
    spend), then falls back to DuckDuckGo, then Wikipedia if that's also
    unavailable (both seen to be reliable key-less web calls in testing)."""
    try:
        results = zero_search(query)
        if results:
            return results
    except ZeroSearchError:
        pass  # fall through to DuckDuckGo

    try:
        return _duckduckgo(query, max_results)
    except DuckDuckGoSearchException:
        pass  # fall through to Wikipedia

    try:
        return _wikipedia(query, max_results)
    except httpx.HTTPError as exc:
        return {"error": f"web search unavailable: {exc}"}
