"""
persistence_tool.py – Local JSON memory for news deduplication.

Stores IDs of previously sent news items and retrieves recent ones
for follow-up reporting. Uses a local JSON file during development;
swap to Firestore for production.
"""

import os
import json
import hashlib
from datetime import datetime, timedelta
from google.adk.tools import FunctionTool

MEMORY_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "..",
    "memory.json",
)


def _load_memory() -> list[dict]:
    """Load the memory store from disk."""
    if not os.path.exists(MEMORY_FILE):
        return []
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _save_memory(data: list[dict]):
    """Persist the memory store to disk."""
    os.makedirs(os.path.dirname(os.path.abspath(MEMORY_FILE)), exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _hash_id(text: str) -> str:
    """Generate a deterministic ID from a text string."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def check_if_sent(news_title: str, news_url: str) -> str:
    """Check if a news item has already been sent in a previous report.

    Args:
        news_title: The title of the news item.
        news_url: The URL of the news item.

    Returns:
        JSON string indicating if the item was already sent, and if so,
        the date it was sent and its previous summary.
    """
    item_id = _hash_id(f"{news_title}|{news_url}")
    memory = _load_memory()

    for entry in memory:
        if entry.get("id") == item_id:
            return json.dumps({
                "already_sent": True,
                "date_sent": entry.get("date_sent", "unknown"),
                "previous_summary": entry.get("summary", ""),
                "pillar": entry.get("pillar", "unknown"),
            })

    return json.dumps({"already_sent": False})


def mark_as_sent(
    news_title: str,
    news_url: str,
    summary: str,
    pillar: str,
) -> str:
    """Mark a news item as sent (store in memory for deduplication).

    Args:
        news_title: The title of the news item.
        news_url: The URL of the news item.
        summary: A brief summary of the news item.
        pillar: Which content pillar this belongs to
                (agentic_ai, product_engineering, logistics, ecosystem).

    Returns:
        JSON confirmation string.
    """
    item_id = _hash_id(f"{news_title}|{news_url}")
    memory = _load_memory()

    # Update if exists, otherwise append
    found = False
    for entry in memory:
        if entry.get("id") == item_id:
            entry["summary"] = summary
            entry["date_sent"] = datetime.now().strftime("%Y-%m-%d")
            entry["pillar"] = pillar
            found = True
            break

    if not found:
        memory.append({
            "id": item_id,
            "title": news_title,
            "url": news_url,
            "summary": summary,
            "pillar": pillar,
            "date_sent": datetime.now().strftime("%Y-%m-%d"),
        })

    _save_memory(memory)
    return json.dumps({"status": "ok", "id": item_id})


def get_recent_sent(days_back: int = 3) -> str:
    """Retrieve recently sent news items for follow-up reporting.

    Args:
        days_back: How many days back to look (default 3).

    Returns:
        JSON string with a list of recently sent items.
    """
    cutoff = datetime.now() - timedelta(days=days_back)
    memory = _load_memory()

    recent = []
    for entry in memory:
        try:
            sent_date = datetime.strptime(entry.get("date_sent", ""), "%Y-%m-%d")
            if sent_date >= cutoff:
                recent.append(entry)
        except ValueError:
            continue

    return json.dumps({
        "status": "ok",
        "count": len(recent),
        "items": recent,
    })


# Export as ADK FunctionTools
check_if_sent_tool = FunctionTool(func=check_if_sent)
mark_as_sent_tool = FunctionTool(func=mark_as_sent)
get_recent_sent_tool = FunctionTool(func=get_recent_sent)
