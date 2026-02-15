"""
Configuration constants for The Architect agent.
"""

from datetime import datetime

# ── Model ────────────────────────────────────────────────────
MODEL_NAME = "gemini-2.5-flash"

# ── Recipient ────────────────────────────────────────────────
RECIPIENT_EMAIL = "manuel.henao.p@hotmail.com"

# ── Scoring & Policies ──────────────────────────────────────
RELEVANCE_THRESHOLD = 8       # only items scoring > 8 proceed
MAX_NEWS_ITEMS = 5            # noise-control cap
FOLLOW_UP_DAYS = 3            # look back N days for follow-ups

# ── Content Pillars ──────────────────────────────────────────
PILLARS = {
    "agentic_ai": {
        "name": "Agentic AI & Frameworks",
        "keywords": [
            "agentic AI", "AI agent framework", "ADK", "LangChain",
            "CrewAI", "AutoGen", "ReAct pattern", "planning agent",
            "multi-agent orchestration", "tool-use LLM", "function calling",
            "agent memory", "agent evaluation",
        ],
        "arxiv_categories": ["cs.AI", "cs.MA"],
    },
    "product_engineering": {
        "name": "Product Engineering & Architecture",
        "keywords": [
            "AI-native product", "LLM product architecture",
            "RAG pipeline", "vector database production",
            "inference optimization", "model serving", "MLOps",
            "AI product launch", "developer tools AI",
        ],
        "arxiv_categories": ["cs.SE", "cs.AI"],
    },
    "logistics": {
        "name": "Next-Gen Logistics",
        "keywords": [
            "warehouse automation", "CEDI automation",
            "route optimization algorithm", "last mile delivery AI",
            "first mile logistics", "supply chain AI",
            "autonomous delivery", "fleet optimization",
            "logistics robotics", "digital twin logistics",
        ],
        "arxiv_categories": ["cs.RO", "cs.AI"],
    },
    "ecosystem": {
        "name": "Ecosystem Tech News",
        "keywords": [
            "Google AI", "NVIDIA AI", "OpenAI", "Anthropic",
            "Meta AI", "Microsoft AI", "Apple AI",
            "GPU infrastructure", "AI chip", "model release",
            "AI regulation", "AI safety", "open source LLM",
        ],
        "arxiv_categories": ["cs.AI", "cs.LG"],
    },
}

# ── Substack / Newsletter Sources ────────────────────────────
SUBSTACK_FEEDS = [
    # Top AI & Tech voices
    "https://simonwillison.substack.com/feed",
    "https://www.oneusefulthing.org/feed",        # Ethan Mollick
    "https://www.lennysnewsletter.com/feed",       # Lenny Rachitsky
    "https://thealgorithmicbridge.substack.com/feed",
    "https://thesequence.substack.com/feed",
    "https://importai.substack.com/feed",          # Jack Clark
    "https://aisupremacy.substack.com/feed",
    "https://www.interconnects.ai/feed",           # Nathan Lambert
    "https://benn.substack.com/feed",              # Benn Stancil
    "https://garymarcus.substack.com/feed",        # Gary Marcus
]

# ── Date helpers ─────────────────────────────────────────────
def today_str() -> str:
    """Return today's date as YYYY-MM-DD."""
    return datetime.now().strftime("%Y-%m-%d")

def report_subject_prefix() -> str:
    """Return the email subject prefix with today's date."""
    return f"☕ Intelligence Report | {today_str()}"
