# MillBrain — AI Maintenance Assistant

> Autonomous equipment diagnostic agent for a 100-machine paper manufacturing plant.

**Live demo:** [https://rahul-the-coder.github.io/millbrain-deploy/](https://rahul-the-coder.github.io/millbrain-deploy/)

---

## What It Does

When an equipment alarm fires, MillBrain:

1. Queries a SQLite plant database for live sensor readings and maintenance history
2. Scores component failure risk using a custom confidence formula
3. Retrieves relevant troubleshooting procedures via RAG (ChromaDB + sentence-transformers)
4. Delivers a structured diagnosis with a recommended action and LOTO safety citation

**Not predictive maintenance. Not ML. Reactive + RAG + LLM reasoning.**

---

## Project Structure

```
millbrain/
├── data/
│   ├── millbrain.db          # SQLite plant database (100 machines, 5 tables)
│   ├── chroma_db/            # ChromaDB vector store (13 SOP documents, 32 chunks)
│   └── PdM_*.csv             # Raw source datasets
├── docs/
│   ├── project_overview.md
│   ├── data_exploration_summary.md
│   └── *.md                  # 13 RAG knowledge base documents
├── scripts/
│   ├── confidence.py         # Failure risk scoring formula
│   ├── context_builder.py    # Assembles DB context for LLM
│   ├── load_data.py          # CSV → SQLite loader
│   ├── explore_data.py       # Data analysis
│   └── search_api.py         # Flask RAG search API (ChromaDB)
├── skills/                   # OpenClaw agent skill definitions
│   ├── monitor_errors/
│   ├── check_sensors/
│   ├── lookup_maint/
│   ├── search_sop/
│   ├── draft_work_order/
│   ├── answer_question/
│   ├── generate_shift_report/
│   └── ensure_search_api/
├── screenshots/              # Demo screenshots
├── SOUL.md                   # Agent identity and behavioral rules
└── ARCHITECTURE.md           # System design overview
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent platform | OpenClaw |
| LLM | Claude Sonnet 4.6 (via DataExpert proxy) |
| Database | SQLite |
| Vector store | ChromaDB |
| Embedding model | BAAI/bge-small-en-v1.5 (sentence-transformers) |
| Search API | Flask |
| Hosting | Fly.io (persistent volume) |

---

## Running Locally

```bash
# 1. Clone and activate venv
git clone https://github.com/rahul-the-coder/millbrain
cd millbrain
python3 -m venv venv_millbrain
source venv_millbrain/bin/activate
pip install -r requirements.txt

# 2. Load the database
python scripts/load_data.py

# 3. Start the search API
python scripts/search_api.py --db data/chroma_db

# 4. Run OpenClaw with SOUL.md and skills pointing to local paths
```

---

## Dataset

Microsoft Azure Predictive Maintenance dataset (Kaggle):
- 100 machines across 4 models
- ~876,000 telemetry records (volt, rotate, pressure, vibration)
- 3,919 error events, 761 failures, 3,286 maintenance records
- Date range: 2015-01-01 to 2016-01-01

---

## Sample Questions

See [`TEST_QUESTIONS.md`](TEST_QUESTIONS.md) for demo queries to try in the live agent.
