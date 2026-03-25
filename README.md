# AI News Intelligence System (FastAPI + Postgres + LLM)

Production-ready scaffold for an AI News Intelligence System:

- Ingests news from RSS (BBC, Al Jazeera, Reuters)
- Extracts full articles with `newspaper3k`
- Deduplicates via embeddings (`sentence-transformers`)
- Generates AI summaries + key insights via either **Ollama (local)** or **Groq (API)**
- Clusters related stories
- Generates a daily intelligence report
- Stores everything in PostgreSQL
- Runs pipeline hourly via APScheduler
- Simple frontend dashboard (HTML/CSS/JS)

## 1) Prereqs

- Python **3.10**
- PostgreSQL 14+
  Choose one LLM option:

- Ollama (local) installed and running: https://ollama.com
- OR Groq API key: https://console.groq.com

If using Ollama, pull a model (example):

```bash
ollama pull llama3.1
```

## 2) Create Python 3.10 virtual environment

From the repo root (`ai-news-agent/`):

```bash
python -m venv .venv
```

Activate:

- PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

- CMD:

```bat
.venv\Scripts\activate.bat
```

## 3) Install dependencies

```bash
pip install -r backend/requirements.txt
```

> Note: `sentence-transformers` installs PyTorch; first install may take a while.

## 4) Configure environment

Copy the example env file and edit:

```bash
copy .env.example .env
```

Set:

- `DATABASE_URL`
- `LLM_PROVIDER` (`ollama` or `groq`)
- If `LLM_PROVIDER=ollama`: `OLLAMA_MODEL`
- If `LLM_PROVIDER=groq`: `GROQ_API_KEY` and `GROQ_MODEL`
- (Optional) `RSS_FEEDS` as JSON

## 5) Create database schema

Create a database (example):

```sql
CREATE DATABASE ai_news;
```

Then run the schema script:

```bash
psql "postgresql://postgres:postgres@localhost:5432/ai_news" -f backend/scripts/schema.sql
```

## 6) Start backend API

```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```

API docs:

- http://localhost:8000/docs

## 7) Run the ingestion pipeline manually

```bash
python -m backend.pipeline.run_once
```

## 8) Hourly automation

When `SCHEDULER_ENABLED=true`, the backend starts the scheduler on startup and runs the pipeline every hour (`SCHEDULER_INTERVAL_MINUTES`).

For stable scheduler behavior, run Uvicorn **without** `--reload` (reload spawns multiple processes and can start multiple schedulers).

## 9) Open the frontend

Open `frontend/index.html` in your browser.

If you use VS Code “Live Server”, set `CORS_ALLOW_ORIGINS` to match its origin (commonly `http://127.0.0.1:5500`).

---

## Endpoints

- `GET /news/latest?limit=50`
- `GET /news/category/{category}?limit=50`
- `GET /news/source/{source}?limit=50`
- `GET /news/search?q=query&limit=50`
- `GET /news/daily-report?date=YYYY-MM-DD`

Categories:

- `Politics`, `Economy`, `Science`, `Technology`, `World`

---

## Notes / Non-goals

- Docker deployment intentionally deferred.
- Reuters RSS availability varies by region/account; configure `RSS_FEEDS` if the default feed blocks you.
