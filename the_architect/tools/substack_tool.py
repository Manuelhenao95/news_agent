"""
substack_tool.py – RSS-first newsletter scraper.

Fetches posts from predefined Substack / newsletter RSS feeds.
Falls back to basic HTTP scraping if RSS is unavailable.
"""

import json
from datetime import datetime, timedelta
from google.adk.tools import FunctionTool

try:
    import feedparser
except ImportError:
    feedparser = None

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    requests = None
    BeautifulSoup = None

from the_architect.config import SUBSTACK_FEEDS


def scrape_newsletters(days_back: int = 2, max_per_feed: int = 3) -> str:
    """Scrape recent posts from predefined AI/tech newsletter feeds.

    Fetches the latest articles from curated Substack and newsletter
    RSS feeds. Returns only posts published within the last `days_back` days.

    Args:
        days_back: Only include posts from the last N days (default 2).
        max_per_feed: Maximum posts to take from each feed (default 3).

    Returns:
        A JSON string with a list of newsletter posts, each containing
        title, summary, link, author, and published date.
    """
    if feedparser is None:
        return json.dumps({
            "status": "error",
            "message": "The 'feedparser' package is not installed. Run: pip install feedparser",
        })

    cutoff = datetime.now() - timedelta(days=days_back)
    all_posts = []

    for feed_url in SUBSTACK_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            feed_title = feed.feed.get("title", feed_url)

            count = 0
            for entry in feed.entries:
                if count >= max_per_feed:
                    break

                # Parse publication date
                pub_date = None
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    pub_date = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                    pub_date = datetime(*entry.updated_parsed[:6])

                # Skip old entries
                if pub_date and pub_date < cutoff:
                    continue

                # Extract clean summary
                summary = ""
                if hasattr(entry, "summary"):
                    if BeautifulSoup:
                        summary = BeautifulSoup(
                            entry.summary, "html.parser"
                        ).get_text()[:400]
                    else:
                        summary = entry.summary[:400]

                all_posts.append({
                    "title": entry.get("title", "No title"),
                    "summary": summary,
                    "link": entry.get("link", ""),
                    "author": entry.get("author", feed_title),
                    "source_feed": feed_title,
                    "published": pub_date.strftime("%Y-%m-%d") if pub_date else "unknown",
                })
                count += 1

        except Exception as e:
            # Log but don't fail – best-effort scraping
            all_posts.append({
                "title": f"[Feed error: {feed_url}]",
                "summary": str(e),
                "link": feed_url,
                "author": "error",
                "source_feed": feed_url,
                "published": "error",
            })

    return json.dumps({
        "status": "ok",
        "count": len(all_posts),
        "posts": all_posts,
    })


# Export as ADK FunctionTool
scrape_newsletters_tool = FunctionTool(func=scrape_newsletters)
