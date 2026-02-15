"""
arxiv_tool.py – arXiv paper search and parsing.

Uses the `arxiv` Python library to search cs.AI, cs.LG, cs.RO
for recent papers matching pillar-specific queries.
"""

import json
from datetime import datetime, timedelta
from google.adk.tools import FunctionTool

try:
    import arxiv
except ImportError:
    arxiv = None


def search_arxiv_papers(
    query: str,
    categories: str = "cs.AI,cs.LG",
    max_results: int = 10,
    days_back: int = 7,
) -> str:
    """Search arXiv for recent academic papers matching a query.

    Args:
        query: Natural language search query (e.g. "multi-agent orchestration").
        categories: Comma-separated arXiv categories (e.g. "cs.AI,cs.LG").
        max_results: Maximum number of results to return (default 10).
        days_back: Only return papers published within the last N days.

    Returns:
        A JSON string with a list of paper results, each containing
        title, authors, abstract, published date, categories, and pdf_url.
    """
    if arxiv is None:
        return json.dumps({
            "status": "error",
            "message": "The 'arxiv' package is not installed. Run: pip install arxiv",
        })

    # Build category filter
    cat_list = [c.strip() for c in categories.split(",")]
    cat_query = " OR ".join(f"cat:{c}" for c in cat_list)
    full_query = f"({query}) AND ({cat_query})"

    cutoff_date = datetime.now() - timedelta(days=days_back)

    try:
        client = arxiv.Client()
        search = arxiv.Search(
            query=full_query,
            max_results=max_results * 2,  # over-fetch to filter by date
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )

        results = []
        for paper in client.results(search):
            # Filter by publication date
            pub_date = paper.published.replace(tzinfo=None)
            if pub_date < cutoff_date:
                continue

            results.append({
                "title": paper.title,
                "authors": [a.name for a in paper.authors[:5]],
                "abstract": paper.summary[:500],
                "published": pub_date.strftime("%Y-%m-%d"),
                "categories": paper.categories,
                "pdf_url": paper.pdf_url,
                "arxiv_id": paper.entry_id.split("/")[-1],
            })

            if len(results) >= max_results:
                break

        return json.dumps({
            "status": "ok",
            "count": len(results),
            "results": results,
        })
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})


# Export as ADK FunctionTool
search_arxiv_tool = FunctionTool(func=search_arxiv_papers)
