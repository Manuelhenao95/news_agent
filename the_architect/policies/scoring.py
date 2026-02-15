"""
scoring.py – Relevance scoring and policy enforcement tools.

These FunctionTools let the agent validate its curated items
against the configured policies before synthesis.
"""

import json
from google.adk.tools import FunctionTool
from the_architect.config import RELEVANCE_THRESHOLD, MAX_NEWS_ITEMS


def validate_report_items(items_json: str) -> str:
    """Validate and filter a list of curated news items against policies.

    Enforces:
    - RelevanceThresholdPolicy: only items with score > threshold pass
    - NoiseControlPolicy: maximum of 5 items in the final report

    Args:
        items_json: A JSON string containing a list of objects, each with
                    at least 'title', 'score' (int 1-10), 'pillar', and 'summary'.

    Returns:
        JSON string with the filtered list, sorted by score descending,
        plus a 'quiet_day' flag if no items pass the threshold.
    """
    try:
        items = json.loads(items_json)
    except json.JSONDecodeError:
        return json.dumps({
            "status": "error",
            "message": "Invalid JSON input. Send a JSON array of news items.",
        })

    if not isinstance(items, list):
        return json.dumps({
            "status": "error",
            "message": "Expected a JSON array of news items.",
        })

    # Filter by relevance threshold
    qualified = [
        item for item in items
        if item.get("score", 0) > RELEVANCE_THRESHOLD
    ]

    # Sort by score descending
    qualified.sort(key=lambda x: x.get("score", 0), reverse=True)

    # Cap at max news items
    qualified = qualified[:MAX_NEWS_ITEMS]

    quiet_day = len(qualified) == 0

    return json.dumps({
        "status": "ok",
        "qualified_count": len(qualified),
        "quiet_day": quiet_day,
        "items": qualified,
        "message": (
            "No disruptive signals detected today. All items scored below the threshold."
            if quiet_day
            else f"{len(qualified)} items passed the relevance filter (threshold > {RELEVANCE_THRESHOLD})."
        ),
    })


def enforce_architecture_section(item_json: str) -> str:
    """Ensure a Product Engineering item includes a technical architecture section.

    For Pillar 2 (Product Engineering & Architecture), each news item
    MUST include an 'architecture' field with a technical explanation.
    If missing, this tool returns instructions for the agent to infer one.

    Args:
        item_json: JSON string of a single news item with at least
                   'title', 'pillar', and optionally 'architecture'.

    Returns:
        JSON string indicating compliance status and instructions if needed.
    """
    try:
        item = json.loads(item_json)
    except json.JSONDecodeError:
        return json.dumps({"status": "error", "message": "Invalid JSON input."})

    pillar = item.get("pillar", "")
    has_arch = bool(item.get("architecture", "").strip())

    if pillar == "product_engineering" and not has_arch:
        return json.dumps({
            "status": "missing_architecture",
            "message": (
                "This item belongs to the Product Engineering pillar. "
                "You MUST include a 'architecture' section. "
                "If the architecture is not publicly documented, infer "
                "and propose the most likely technical architecture based "
                "on available information."
            ),
        })

    return json.dumps({
        "status": "ok",
        "message": "Item passes the architecture requirement check.",
    })


def generate_no_news_message() -> str:
    """Generate the 'quiet day' fallback message for the email report.

    Returns:
        JSON string with the quiet-day message content.
    """
    return json.dumps({
        "status": "quiet_day",
        "subject_suffix": "Quiet Day ☁️",
        "html_block": """
        <div style="text-align: center; padding: 40px 20px;">
            <h2 style="color: #64748b; font-weight: 400;">☁️ Quiet Day on the Wire</h2>
            <p style="color: #94a3b8; font-size: 16px; max-width: 500px; margin: 0 auto;">
                No disruptive signals detected today. All scanned sources returned
                noise below the relevance threshold.<br><br>
                <em>"Sometimes the most productive thing you can do is reduce your
                information intake."</em> — Zero-latency wisdom.
            </p>
        </div>
        """,
    })


# Export as ADK FunctionTools
validate_report_tool = FunctionTool(func=validate_report_items)
enforce_architecture_tool = FunctionTool(func=enforce_architecture_section)
no_news_tool = FunctionTool(func=generate_no_news_message)
