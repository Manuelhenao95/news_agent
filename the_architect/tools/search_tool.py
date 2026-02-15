"""
search_tool.py – Web search via Google Search (FunctionTool wrapper).

Uses the `requests` library to call the Google Custom Search JSON API
for date-filtered, pillar-targeted news discovery.
"""

import os
import json
import requests
from datetime import datetime, timedelta
from google.adk.tools import FunctionTool


def search_web_news(query: str, days_back: int = 1) -> str:
    """Search the web for recent AI / Logistics news using Google Custom Search.

    Args:
        query: The search query string (e.g. "agentic AI framework 2026").
        days_back: How many days back to filter results (default 1 = today only).

    Returns:
        A JSON string with a list of search results, each containing
        title, snippet, link, and displayLink.
    """
    api_key = os.getenv("GOOGLE_API_KEY", "")
    cse_id = os.getenv("GOOGLE_CSE_ID", "")

    # If no CSE configured, return a helpful message for the LLM
    if not api_key or not cse_id:
        return json.dumps({
            "status": "fallback",
            "message": (
                "Google Custom Search not configured. "
                "Use your built-in knowledge and the other tools "
                "(arXiv, Substack) to find relevant news."
            ),
        })

    date_restrict = f"d{days_back}"
    params = {
        "key": api_key,
        "cx": cse_id,
        "q": query,
        "dateRestrict": date_restrict,
        "num": 10,
    }

    try:
        resp = requests.get(
            "https://www.googleapis.com/customsearch/v1",
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        results = []
        for item in data.get("items", []):
            results.append({
                "title": item.get("title", ""),
                "snippet": item.get("snippet", ""),
                "link": item.get("link", ""),
                "source": item.get("displayLink", ""),
            })

        return json.dumps({"status": "ok", "count": len(results), "results": results})
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})


# Export as ADK FunctionTool
search_web_news_tool = FunctionTool(func=search_web_news)
