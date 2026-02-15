# 🏗️ The Architect – AI Market Intelligence Agent

> An autonomous agent built with [Google ADK](https://google.github.io/adk-docs/) that curates and analyzes technical breakthroughs in **AI** and **Logistics**, delivering a daily high-fidelity technical report via Gmail.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![ADK](https://img.shields.io/badge/Google%20ADK-1.0%2B-4285F4?logo=google&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-8E75B2?logo=googlegemini&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ What It Does

Every morning, The Architect autonomously:

1. **Searches** the web, arXiv, and top AI newsletters for breaking developments
2. **Curates** findings across 4 content pillars with a 1–10 scoring rubric
3. **Deduplicates** against previously reported items using a local memory store
4. **Validates** against editorial policies (score threshold, noise cap, architecture checks)
5. **Synthesizes** deep-dive analyses with technical architecture breakdowns and engineering analogies
6. **Delivers** a professional HTML email report to your inbox

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+** (recommended: `brew install python@3.12`)
- **Gemini API Key** – free at [Google AI Studio](https://aistudio.google.com/apikey)

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/News_agent.git
cd News_agent

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

```bash
# Copy the example environment file
cp .env.example .env
```

Edit `.env` and fill in your values:

```env
GOOGLE_API_KEY=your-gemini-api-key
RECIPIENT_EMAIL=your-email@example.com
```

### Run

```bash
# Option 1: One-click script (recommended)
./run.sh

# Option 2: Direct pipeline
PYTHONPATH="." python3 run_pipeline.py

# Option 3: ADK Web UI (interactive/debug)
adk web
# Then open http://localhost:8000 and select "the_architect"

# Option 4: ADK CLI
adk run the_architect
```

---

## ⏰ Scheduling (Automated Daily Reports)

### Local (macOS cron)

```bash
# Schedule daily at 7:00 AM (your local timezone)
crontab -e
# Add this line:
0 7 * * * /path/to/News_agent/run.sh >> /path/to/News_agent/logs/cron.log 2>&1
```

> **Note**: Your Mac must be awake and the project directory accessible at the scheduled time.

### Cloud (Google Cloud)

1. Deploy `run_pipeline.py` as a **Cloud Function** (Python 3.10+)
2. Create a **Cloud Scheduler** job:
   ```bash
   gcloud scheduler jobs create http the-architect-daily \
     --schedule="0 7 * * *" \
     --time-zone="America/Bogota" \
     --uri="YOUR_CLOUD_FUNCTION_URL" \
     --http-method=POST
   ```
3. Swap `persistence_tool.py` to use **Firestore** for persistent memory across invocations

---

## 📧 Gmail Setup (Optional)

Without Gmail configured, the agent saves the report as `last_report.html` and prints to console. To enable email delivery:

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Create Project"** → name it (e.g., `the-architect-agent`)

### Step 2: Enable Gmail API

1. Go to **APIs & Services → Library**
2. Search for **"Gmail API"** → click **Enable**

### Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services → OAuth consent screen**
2. User Type: **External**
3. App name: any name you like
4. Add your Google email as a **test user** under the **Audience** section

### Step 4: Create OAuth Credentials

1. Go to **APIs & Services → Credentials**
2. Click **"Create Credentials" → "OAuth Client ID"**
3. Application type: **Desktop App**
4. Click **Create** → **Download JSON**

### Step 5: Place Credentials

```bash
mv ~/Downloads/client_secret_*.json ./credentials.json
```

### Step 6: First Authorization

Run the agent — a browser window will open for Google OAuth. After authorizing, a `token.json` file is saved automatically for future runs.

---

## 🏗️ Architecture

```
News_agent/
├── the_architect/                # ADK agent package
│   ├── __init__.py               # Exports root_agent for ADK discovery
│   ├── agent.py                  # Agent persona, 7-step workflow, 10 tools
│   ├── config.py                 # Content pillars, thresholds, RSS feeds
│   ├── tools/
│   │   ├── search_tool.py        # Google Custom Search API wrapper
│   │   ├── arxiv_tool.py         # arXiv paper search & filtering
│   │   ├── substack_tool.py      # RSS newsletter scraper (10 feeds)
│   │   ├── persistence_tool.py   # JSON memory for deduplication
│   │   └── gmail_tool.py         # Gmail API sender + console fallback
│   ├── policies/
│   │   └── scoring.py            # Policy enforcement (threshold, cap, arch)
│   └── templates/
│       └── email_template.html   # Dark-themed HTML email template
├── run_pipeline.py               # Pipeline runner / Cloud Function entrypoint
├── run.sh                        # Manual/cron launcher with logging
├── requirements.txt
├── .env.example                  # Environment template
└── .gitignore
```

### Agentic Workflow

```mermaid
graph LR
    A[🔔 Trigger] --> B[📋 Plan Queries]
    B --> C[🔍 Search]
    C --> D[🧹 Curate & Dedup]
    D --> E[✅ Validate Policies]
    E --> F[✍️ Synthesize]
    F --> G[📧 Send Email]
    G --> H[💾 Persist Memory]

    C --> C1[Web News]
    C --> C2[arXiv Papers]
    C --> C3[RSS Newsletters]
```

### Tools Registered (10)

| Tool | Type | Purpose |
|------|------|---------|
| `search_web_news` | Collection | Google Custom Search with date filtering |
| `search_arxiv_papers` | Collection | arXiv API (cs.AI, cs.LG, cs.RO, cs.SE, cs.MA) |
| `scrape_newsletters` | Collection | RSS feeds from 10 top AI newsletters |
| `check_if_sent` | Memory | Dedup check against previous reports |
| `mark_as_sent` | Memory | Record reported items |
| `get_recent_sent` | Memory | Retrieve items for follow-up radar |
| `validate_report_items` | Policy | Score threshold (>8) + noise cap (max 5) |
| `enforce_architecture_section` | Policy | Require architecture analysis for Pillar 2 |
| `generate_no_news_message` | Policy | Quiet-day fallback content |
| `send_email_report` | Delivery | Gmail API / console fallback |

---

## 📊 Content Pillars

| Pillar | Focus | Primary Sources |
|--------|-------|-----------------|
| 🤖 **Agentic AI & Frameworks** | ADK, LangChain, CrewAI, ReAct, multi-agent systems | arXiv, Web |
| 🏗️ **Product Engineering** | AI-native products, RAG pipelines, MLOps | Web, Newsletters |
| 🚚 **Next-Gen Logistics** | CEDI automation, route optimization, last-mile AI | Web, arXiv |
| 🌐 **Ecosystem Tech News** | Google, NVIDIA, OpenAI strategic moves | Web, Newsletters |

---

## 📊 Scoring Rubric

Each finding is scored 1–10:

| Criterion | Weight | Description |
|-----------|--------|-------------|
| Technical Depth | 40% | Novel architecture/algorithm vs. press release? |
| Ecosystem Impact | 30% | Shifts competitive landscape or enables new capabilities? |
| Actionability | 20% | Can an engineer act on this today? |
| Recency | 10% | Published in the last 24–48 hours? |

Only items scoring **>8** make it into the report. Maximum **5 items** per report.

---

## 🔧 Configuration

All configuration is centralized in `the_architect/config.py`:

- **Model**: `gemini-2.5-flash` (configurable)
- **Score threshold**: 8/10
- **Max items per report**: 5
- **arXiv categories**: cs.AI, cs.LG, cs.RO, cs.SE, cs.MA
- **Newsletter feeds**: 10 curated top AI voices (Lenny Rachitsky, The Batch, etc.)
- **Search lookback**: 1 day (web), 7 days (arXiv), 2 days (newsletters)

---

## 📝 License

MIT License – see [LICENSE](LICENSE) for details.
