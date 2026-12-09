# AI Job Hunter

A continuously running job discovery and application-management platform.

## Current starter status
This repository contains the initial FastAPI backend scaffold:
- SQLite by default, PostgreSQL supported through `DATABASE_URL`
- Job ingestion API and duplicate protection
- Transparent rule-based match scoring
- 30-minute scheduler
- Application state tracking
- Safe auto-apply interface that defaults to **disabled**
- AI and browser automation integration points

It does **not** silently submit applications out of the box. Before enabling submission, configure truthful profile facts, approved answer templates, allowed sources, and a compliant application adapter. Sites that prohibit automation, require CAPTCHA solving, or ask unverified legal/sensitive questions must be skipped or paused.

## Requirements
- Python 3.11+
- Optional: PostgreSQL
- Optional: OpenAI API key for future AI enrichment
- Optional: Playwright for supported browser workflows

## Windows setup (PowerShell)
```powershell
cd ai-job-hunter
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs

## Run the scheduler
Set `ENABLE_SCHEDULER=true` in `.env`, then start the API. For production, run the scheduler as a separate worker process so multiple API replicas do not start duplicate schedules.

## First API workflow
1. `GET /health`
2. `POST /profile` with verified facts.
3. `POST /jobs` to ingest a job from an authorized source.
4. `GET /jobs` to inspect scored jobs.
5. `POST /jobs/{job_id}/prepare` to create an application record.
6. Keep `AUTO_APPLY_ENABLED=false` until the application adapter, source permissions, and profile are verified.

## Planned integrations
Implement one adapter per source in `app/sources/`. Prefer official APIs, feeds, or employer career pages that permit automated access. Do not scrape behind login walls or bypass anti-bot controls.
# ai-job-hunter
