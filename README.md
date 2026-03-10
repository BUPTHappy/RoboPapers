# RoboPapers

Daily discovery engine for impactful Embodied AI research.

## Phase 1 status

Implemented from `techdoc.md` Phase 1 checklist:

- arXiv crawler for `cs.RO` + `cs.AI` (`backend/app/pipeline/crawler.py`)
- basic scoring (venue + recency only) (`backend/app/pipeline/scorer.py`)
- 3 manual seed papers + structured explanations (`backend/app/services/seeds.py`)
- PostgreSQL schema + Alembic migration (`backend/alembic/`)
- FastAPI endpoints:
  - `GET /api/papers/today`
  - `GET /api/papers?page=&size=&tag=`
- Next.js homepage + archive page (`frontend/app/page.tsx`, `frontend/app/archive/page.tsx`)
- Docker Compose local dev (`docker-compose.yml`)

## Phase 2 status

Implemented:

- Semantic Scholar enrichment (`backend/app/pipeline/enricher.py`)
- Anthropic structured explanation generation (`backend/app/services/anthropic_client.py`)
- Full 4-dimension scoring + anti-spam/diversity filters (`backend/app/pipeline/scorer.py`)
- Auto tag assignment (`backend/app/pipeline/tagger.py`)
- Redis caching for `/api/papers/today` and `/api/papers` (`backend/app/services/cache.py`)
- Daily pipeline trigger endpoint with API key (`POST /pipeline/trigger`)
- GitHub Actions daily cron (`.github/workflows/daily.yml`)

## Run locally (Docker)

```bash
cp .env.example .env
# fill ANTHROPIC_API_KEY in .env if you want AI-generated explanations
docker compose up --build
```

Then open:

- Frontend: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`

## Run backend only (without Docker)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload --port 8000
```

## Project layout

- `backend/`: FastAPI, SQLAlchemy models, Alembic migration, Phase 1 pipeline code
- `frontend/`: Next.js app with daily and archive pages
- `docker-compose.yml`: db + api + frontend local orchestration

