# RoboPapers — Technical Design Document

> A daily discovery engine for impactful Embodied AI research.
> One paper per day. Structured deep-dive explanation. Categorized archive.

---

## Table of Contents

1. [Product Scope](#1-product-scope)
2. [Tech Stack](#2-tech-stack)
3. [System Architecture](#3-system-architecture)
4. [Data Pipeline](#4-data-pipeline)
5. [Paper Scoring Algorithm](#5-paper-scoring-algorithm)
6. [AI Explanation Generation](#6-ai-explanation-generation)
7. [Database Schema](#7-database-schema)
8. [Backend API](#8-backend-api)
9. [Frontend](#9-frontend)
10. [Automation & CI/CD](#10-automation--cicd)
11. [Repository Structure](#11-repository-structure)
12. [MVP Roadmap](#12-mvp-roadmap)

---

## 1. Product Scope

### Core Features

**Daily Paper Feed**
- Select 1 paper per day via automated scoring pipeline
- Generate structured deep-dive explanation via Anthropic Claude API
- Fixed explanation schema: TL;DR → Problem → Key Idea → Method → Experiments → Limitations → Why It Matters

**Paper Archive**
- All historically featured papers
- Filter by sub-domain tag, sort by date / score / citations
- Full-text search by title and author

**GitHub README Auto-Update**
- Daily paper summary pushed to `README.md` via GitHub Actions

### Sub-domain Tags

```
robot-manipulation   navigation         vla
robot-learning       diffusion-policy   sim-to-real
multimodal-robotics  legged-robotics
```

---

## 2. Tech Stack

### Backend

| Component | Choice | Notes |
|-----------|--------|-------|
| Language | Python 3.12 | |
| Web framework | FastAPI 0.111 | Async, OpenAPI auto-docs |
| Task queue | Celery 5.4 | Distributed task execution |
| Message broker | Redis 7 | Celery broker + result backend |
| Cache | Redis 7 | API response cache, daily paper cache |
| ORM | SQLAlchemy 2.0 (async) | With `asyncpg` driver |
| Migrations | Alembic | |
| Validation | Pydantic v2 | Request/response schemas |
| HTTP client | `httpx` (async) | All external API calls |
| Scheduling | Celery Beat | Cron-style periodic tasks |

### Database

| Component | Choice | Notes |
|-----------|--------|-------|
| Primary DB | PostgreSQL 16 | Papers, explanations, scores |
| Full-text search | PostgreSQL `tsvector` | Native FTS, no extra infra |
| Cache / broker | Redis 7 | Via `redis-py` async client |

### AI / LLM

| Component | Choice | Notes |
|-----------|--------|-------|
| Provider | Anthropic | |
| Model | `claude-sonnet-4-5` | Explanation generation |
| SDK | `anthropic` Python SDK 0.30+ | Async client |
| Structured output | XML tags in prompt | Parse sections deterministically |

### Frontend

| Component | Choice | Notes |
|-----------|--------|-------|
| Framework | Next.js 14 (App Router) | |
| Language | TypeScript 5 | |
| Styling | Tailwind CSS 3.4 | |
| UI components | shadcn/ui | Radix primitives + Tailwind |
| Data fetching | React Server Components + SWR | SSR for SEO, SWR for client cache |
| Rendering | ISR (Incremental Static Regeneration) | `revalidate = 3600` for archive |
| Icons | Lucide React | |

### Infrastructure

| Component | Choice | Notes |
|-----------|--------|-------|
| Frontend hosting | Vercel | Auto-deploy from `main` |
| Backend hosting | Railway | FastAPI + Celery worker |
| Database hosting | Railway PostgreSQL | Managed Postgres 16 |
| Redis hosting | Railway Redis | |
| Automation | GitHub Actions | Daily cron pipeline trigger |
| Error tracking | Sentry | Both backend + frontend |
| Uptime monitoring | Better Uptime | HTTP checks every 1 min |
| Secrets management | GitHub Secrets + Railway Env | |

### Dev Tooling

```
uv              # Python package manager (fast, replaces pip+venv)
ruff            # Linter + formatter (replaces flake8/black/isort)
mypy            # Static type checking
pytest          # Testing, with pytest-asyncio
pre-commit      # Hooks: ruff + mypy on commit
docker compose  # Local dev environment
```

---

## 3. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        GitHub Actions                           │
│                     Daily cron (02:00 UTC)                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP POST /pipeline/trigger
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FastAPI Backend                           │
│                                                                 │
│   /pipeline/trigger  →  enqueue Celery tasks                    │
│   /api/papers        →  paginated paper list                    │
│   /api/papers/today  →  daily featured paper                    │
│   /api/papers/:id    →  single paper + explanation              │
└──────┬─────────────────────────────────────┬────────────────────┘
       │                                     │
       ▼                                     ▼
┌─────────────────┐                 ┌────────────────────┐
│  Celery Worker  │                 │    PostgreSQL 16    │
│                 │                 │                     │
│  1. crawl       │   read/write    │  papers             │
│  2. enrich      │◄───────────────►│  explanations       │
│  3. score       │                 │  daily_selections   │
│  4. select      │                 └────────────────────┘
│  5. explain     │
│  6. update_gh   │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐     ┌──────────────────┐     ┌──────────────┐
│  Anthropic API  │     │  Semantic Scholar │     │  arXiv API   │
│  claude-sonnet  │     │  API             │     │              │
└─────────────────┘     └──────────────────┘     └──────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                     Next.js Frontend (Vercel)                   │
│                                                                 │
│   /              today's paper + explanation                    │
│   /archive       all papers, filter by tag                      │
│   /paper/[id]    full paper detail page                         │
│   /trending      sub-domain trends (30d)                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Data Pipeline

### Pipeline Steps (Daily, 02:00 UTC)

#### Step 1 — Crawl arXiv

```python
# backend/pipeline/crawler.py

import httpx
import xml.etree.ElementTree as ET
from datetime import date, timedelta

ARXIV_API = "https://export.arxiv.org/api/query"
CATEGORIES = ["cs.RO", "cs.AI", "cs.CV", "cs.LG"]

async def crawl_arxiv(since: date) -> list[dict]:
    papers = []
    for cat in CATEGORIES:
        params = {
            "search_query": f"cat:{cat}",
            "start": 0,
            "max_results": 200,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }
        async with httpx.AsyncClient() as client:
            r = await client.get(ARXIV_API, params=params)
        root = ET.fromstring(r.text)
        for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
            published = entry.find("{http://www.w3.org/2005/Atom}published").text[:10]
            if published < str(since):
                break
            papers.append(parse_entry(entry))
    return deduplicate(papers)
```

**Fields extracted:** `arxiv_id`, `title`, `authors`, `abstract`, `categories`, `published_date`, `url_pdf`

#### Step 2 — Enrich via Semantic Scholar

```python
# backend/pipeline/enricher.py

S2_API = "https://api.semanticscholar.org/graph/v1/paper"
FIELDS = "citationCount,venue,year,externalIds,publicationVenue"

async def enrich_paper(arxiv_id: str) -> dict:
    url = f"{S2_API}/arXiv:{arxiv_id}"
    async with httpx.AsyncClient() as client:
        r = await client.get(url, params={"fields": FIELDS})
    if r.status_code != 200:
        return {}
    data = r.json()
    return {
        "citations": data.get("citationCount", 0),
        "venue": data.get("venue", ""),
        "s2_paper_id": data.get("paperId"),
    }
```

**Rate limit:** Semantic Scholar free tier = 100 req/5min. Use `asyncio.Semaphore(10)` + 1s delay between batches.

#### Step 3 — Tag Assignment

```python
# backend/pipeline/tagger.py

TAG_KEYWORDS: dict[str, list[str]] = {
    "robot-manipulation": ["manipulation", "grasping", "dexterous", "contact", "pick", "place"],
    "navigation":         ["navigation", "path planning", "obstacle", "SLAM", "localization"],
    "vla":                ["vision-language-action", "VLA", "language-conditioned", "foundation policy"],
    "diffusion-policy":   ["diffusion policy", "score matching", "denoising", "DDPM", "flow matching"],
    "sim-to-real":        ["sim-to-real", "domain randomization", "transfer", "simulation"],
    "robot-learning":     ["imitation learning", "reinforcement learning", "reward", "demonstration"],
    "legged-robotics":    ["legged", "bipedal", "quadruped", "locomotion", "walking"],
    "multimodal-robotics":["multimodal", "vision-language", "perception", "embodied"],
}

def assign_tags(title: str, abstract: str) -> list[str]:
    text = (title + " " + abstract).lower()
    return [tag for tag, kws in TAG_KEYWORDS.items() if any(kw.lower() in text for kw in kws)]
```

#### Step 4 — Score & Select

See [Section 5](#5-paper-scoring-algorithm).

#### Step 5 — Generate Explanation

See [Section 6](#6-ai-explanation-generation).

#### Step 6 — Update GitHub README

```python
# backend/pipeline/github_updater.py
import base64
import httpx

async def update_readme(paper: dict, explanation: dict, token: str, repo: str):
    api = f"https://api.github.com/repos/{repo}/contents/README.md"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    # Get current SHA
    async with httpx.AsyncClient() as client:
        r = await client.get(api, headers=headers)
    sha = r.json()["sha"]

    new_content = render_readme_template(paper, explanation)
    encoded = base64.b64encode(new_content.encode()).decode()

    async with httpx.AsyncClient() as client:
        await client.put(api, headers=headers, json={
            "message": f"chore: daily paper update {paper['featured_date']}",
            "content": encoded,
            "sha": sha,
        })
```

---

## 5. Paper Scoring Algorithm

### Formula

```
score = (
    0.35 * venue_score(paper)
  + 0.25 * citation_score(paper)
  + 0.25 * recency_score(paper)
  + 0.15 * popularity_score(paper)
)
```

### Venue Score

```python
VENUE_SCORES = {
    # Tier S
    "CoRL": 10, "RSS": 10, "NeurIPS": 10,
    # Tier A
    "CVPR": 9, "ICLR": 9, "ICML": 9,
    # Tier B
    "ICRA": 8, "IROS": 8, "ECCV": 8, "ICCV": 8,
    # arXiv preprint
    "arXiv": 5,
}

def venue_score(venue: str) -> float:
    return VENUE_SCORES.get(venue, 4) / 10.0
```

### Citation Score

```python
import math

def citation_score(citations: int, max_citations: int) -> float:
    if max_citations == 0:
        return 0.0
    return math.log10(citations + 1) / math.log10(max_citations + 1)
```

### Recency Score

```python
from datetime import date

def recency_score(published: date) -> float:
    days_old = (date.today() - published).days
    if days_old <= 7:    return 1.0
    if days_old <= 30:   return 0.9
    if days_old <= 180:  return 0.8
    if days_old <= 365:  return 0.7
    return 0.5
```

### Anti-Spam Filters

```python
def apply_filters(papers: list[dict]) -> list[dict]:
    filtered = []
    for p in papers:
        title_lower = p["title"].lower()
        # Deprioritize surveys and workshops
        if any(kw in title_lower for kw in ["survey", "review", "workshop", "tutorial"]):
            p["score"] *= 0.5
        # Skip very short abstracts
        if len(p["abstract"].split()) < 150:
            continue
        filtered.append(p)
    return filtered

def apply_diversity_rules(papers: list[dict], recent_history: list[dict]) -> list[dict]:
    # Avoid same sub-domain 3 days in a row
    last_3_tags = [set(p["tags"]) for p in recent_history[-3:]]
    if len(last_3_tags) >= 3 and all(last_3_tags[0] == t for t in last_3_tags):
        dominated_tag = list(last_3_tags[0])[0]
        papers = sorted(papers, key=lambda p: dominated_tag not in p["tags"], reverse=True)
    return papers
```

---

## 6. AI Explanation Generation

### Anthropic Client Setup

```python
# backend/services/anthropic_client.py

from anthropic import AsyncAnthropic

client = AsyncAnthropic()  # reads ANTHROPIC_API_KEY from env

MODEL = "claude-sonnet-4-5"
MAX_TOKENS = 2048
```

### Prompt Design

```python
SYSTEM_PROMPT = """You are an expert Embodied AI researcher with deep knowledge of 
robotics, computer vision, and machine learning. Your task is to write a structured 
explanation of a research paper for an audience of PhD students and senior engineers.

Be precise and technical. Avoid hype. Use concrete terms.
Never say "groundbreaking" or "revolutionary."

Respond strictly in this XML format:

<explanation>
  <tldr>2 sentences max. What was done and why it matters.</tldr>
  <problem>The specific limitation of prior work this paper addresses.</problem>
  <key_idea>The core intuition behind the method. No equations. Use analogies if helpful.</key_idea>
  <method>Step-by-step description of the proposed approach. Name key components.</method>
  <experiments>Which benchmarks. Key metrics. Improvement over strongest baseline.</experiments>
  <limitations>Honest assessment: what does not work, what is not tested.</limitations>
  <why_it_matters>Impact on the field. What follow-up work this enables.</why_it_matters>
</explanation>"""

def build_user_prompt(paper: dict) -> str:
    return f"""Paper Title: {paper['title']}
Venue: {paper.get('venue', 'arXiv')}
Authors: {', '.join(paper['authors'][:5])}

Abstract:
{paper['abstract']}

Generate the structured explanation."""
```

### Generation & Parsing

```python
import xml.etree.ElementTree as ET

async def generate_explanation(paper: dict) -> dict:
    message = await client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_user_prompt(paper)}],
    )
    raw = message.content[0].text
    return parse_explanation_xml(raw)

def parse_explanation_xml(xml_text: str) -> dict:
    root = ET.fromstring(xml_text.strip())
    fields = ["tldr", "problem", "key_idea", "method", "experiments", "limitations", "why_it_matters"]
    return {field: (root.findtext(field) or "").strip() for field in fields}
```

### Cost Estimate

| Volume | Tokens/paper | Cost (Sonnet) |
|--------|-------------|---------------|
| 1 paper/day | ~1,500 input + ~600 output | ~$0.003/day |
| Backfill 500 papers | 500 × ~2,100 | ~$1.50 one-time |

---

## 7. Database Schema

### `papers`

```sql
CREATE TABLE papers (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    arxiv_id        VARCHAR(20) UNIQUE NOT NULL,
    s2_paper_id     VARCHAR(40),
    title           TEXT NOT NULL,
    authors         TEXT[] NOT NULL,
    abstract        TEXT NOT NULL,
    venue           VARCHAR(100),
    year            SMALLINT,
    published_date  DATE,
    url_arxiv       VARCHAR(200),
    url_pdf         VARCHAR(200),
    url_code        VARCHAR(200),
    tags            TEXT[] NOT NULL DEFAULT '{}',
    score           FLOAT,
    citations       INTEGER DEFAULT 0,
    featured_date   DATE,         -- NULL if not yet featured
    created_at      TIMESTAMP DEFAULT now()
);

CREATE INDEX idx_papers_featured_date ON papers(featured_date DESC);
CREATE INDEX idx_papers_tags ON papers USING GIN(tags);
CREATE INDEX idx_papers_score ON papers(score DESC);
CREATE INDEX idx_papers_fts ON papers USING GIN(
    to_tsvector('english', title || ' ' || abstract)
);
```

### `explanations`

```sql
CREATE TABLE explanations (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    paper_id        UUID NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
    tldr            TEXT,
    problem         TEXT,
    key_idea        TEXT,
    method          TEXT,
    experiments     TEXT,
    limitations     TEXT,
    why_it_matters  TEXT,
    model_used      VARCHAR(50),  -- e.g. "claude-sonnet-4-5"
    generated_at    TIMESTAMP DEFAULT now(),
    reviewed        BOOLEAN DEFAULT false
);

CREATE UNIQUE INDEX idx_explanations_paper ON explanations(paper_id);
```

### `daily_selections`

```sql
CREATE TABLE daily_selections (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    paper_id        UUID NOT NULL REFERENCES papers(id),
    selected_date   DATE UNIQUE NOT NULL,
    score_snapshot  FLOAT,
    created_at      TIMESTAMP DEFAULT now()
);
```

---

## 8. Backend API

### Endpoints

```
GET  /api/papers/today          → today's featured paper + explanation
GET  /api/papers?page=&tag=&sort= → paginated paper list
GET  /api/papers/:id            → single paper + explanation
GET  /api/tags                  → list all tags with paper counts
GET  /api/trending?days=30      → tag frequency over N days
POST /pipeline/trigger          → trigger daily pipeline (internal, API key required)
GET  /health                    → health check
```

### Response Schema — Single Paper

```json
{
  "id": "uuid",
  "arxiv_id": "2410.12345",
  "title": "OpenVLA-OFT: ...",
  "authors": ["Author One", "Author Two"],
  "venue": "CoRL",
  "year": 2025,
  "published_date": "2025-10-01",
  "url_arxiv": "https://arxiv.org/abs/2410.12345",
  "url_pdf": "https://arxiv.org/pdf/2410.12345",
  "url_code": "https://github.com/...",
  "tags": ["vla", "robot-learning"],
  "score": 0.87,
  "citations": 42,
  "featured_date": "2026-03-10",
  "explanation": {
    "tldr": "...",
    "problem": "...",
    "key_idea": "...",
    "method": "...",
    "experiments": "...",
    "limitations": "...",
    "why_it_matters": "..."
  }
}
```

### Caching Strategy

```python
# Redis key patterns
CACHE_KEYS = {
    "today":        "papers:today",           # TTL: 1 hour
    "paper":        "papers:{id}",            # TTL: 24 hours
    "archive_page": "papers:page:{n}:{tag}",  # TTL: 1 hour
    "tags":         "tags:all",               # TTL: 6 hours
}
```

---

## 9. Frontend

### Page Routes

| Route | Rendering | Revalidate |
|-------|-----------|------------|
| `/` | ISR | 3600s |
| `/archive` | ISR | 3600s |
| `/paper/[id]` | ISR | 86400s |
| `/trending` | CSR (SWR) | — |

### Key Components

```
components/
├── PaperCard.tsx          # title, venue badge, TL;DR, tags
├── ExplanationView.tsx    # accordion sections for each explanation field
├── TagFilter.tsx          # multi-select tag filter for archive
├── VenueBadge.tsx         # colored badge: CoRL / NeurIPS / arXiv etc.
├── DailyHero.tsx          # homepage hero with today's paper
└── SearchBar.tsx          # client-side FTS against /api/papers
```

### Data Fetching Pattern

```typescript
// app/page.tsx — Server Component
async function getTodaysPaper() {
  const res = await fetch(`${process.env.API_URL}/api/papers/today`, {
    next: { revalidate: 3600 },
  });
  return res.json();
}

export default async function HomePage() {
  const paper = await getTodaysPaper();
  return <DailyHero paper={paper} />;
}
```

```typescript
// app/archive/page.tsx — with SWR for client-side filtering
"use client";
import useSWR from "swr";

const fetcher = (url: string) => fetch(url).then(r => r.json());

export default function ArchivePage() {
  const [tag, setTag] = useState<string | null>(null);
  const { data } = useSWR(`/api/papers?tag=${tag ?? ""}`, fetcher);
  // ...
}
```

---

## 10. Automation & CI/CD

### GitHub Actions — Daily Pipeline

```yaml
# .github/workflows/daily.yml

name: Daily Paper Pipeline

on:
  schedule:
    - cron: "0 2 * * *"   # 02:00 UTC daily
  workflow_dispatch:        # manual trigger

jobs:
  trigger-pipeline:
    runs-on: ubuntu-latest
    steps:
      - name: Trigger backend pipeline
        run: |
          curl -X POST "${{ secrets.API_BASE_URL }}/pipeline/trigger" \
            -H "X-API-Key: ${{ secrets.PIPELINE_API_KEY }}" \
            -H "Content-Type: application/json"

      - name: Wait for completion
        run: sleep 300  # 5 min, then check status

      - name: Health check
        run: |
          curl -f "${{ secrets.API_BASE_URL }}/health" || exit 1
```

### GitHub Actions — Deploy

```yaml
# .github/workflows/deploy.yml

on:
  push:
    branches: [main]

jobs:
  deploy-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          vercel-args: "--prod"

  deploy-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy to Railway
        run: railway up --service backend
        env:
          RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
```

### Required Secrets

```
ANTHROPIC_API_KEY          # Anthropic API key
PIPELINE_API_KEY           # Internal pipeline trigger key
API_BASE_URL               # Backend Railway URL
RAILWAY_TOKEN              # Railway deployment
VERCEL_TOKEN               # Vercel deployment
VERCEL_ORG_ID
VERCEL_PROJECT_ID
GH_PAT                     # GitHub PAT for README updates
SENTRY_DSN                 # Error tracking
```

### Local Dev with Docker Compose

```yaml
# docker-compose.yml

services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: robopapers
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports: ["5432:5432"]

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  api:
    build: ./backend
    command: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
    env_file: .env
    depends_on: [db, redis]
    ports: ["8000:8000"]

  worker:
    build: ./backend
    command: celery -A app.celery worker --loglevel=info
    env_file: .env
    depends_on: [db, redis]

  beat:
    build: ./backend
    command: celery -A app.celery beat --loglevel=info
    env_file: .env
    depends_on: [db, redis]
```

---

## 11. Repository Structure

```
robopapers/
│
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app entrypoint
│   │   ├── celery.py             # Celery app config
│   │   ├── config.py             # Settings via pydantic-settings
│   │   ├── api/
│   │   │   ├── papers.py         # /api/papers routes
│   │   │   ├── pipeline.py       # /pipeline/trigger route
│   │   │   └── health.py
│   │   ├── models/
│   │   │   └── paper.py          # SQLAlchemy models
│   │   ├── schemas/
│   │   │   └── paper.py          # Pydantic schemas
│   │   ├── pipeline/
│   │   │   ├── tasks.py          # Celery task definitions
│   │   │   ├── crawler.py        # arXiv crawling
│   │   │   ├── enricher.py       # Semantic Scholar enrichment
│   │   │   ├── tagger.py         # Sub-domain tag assignment
│   │   │   ├── scorer.py         # Scoring algorithm
│   │   │   ├── selector.py       # Daily paper selection
│   │   │   └── github_updater.py # README update
│   │   └── services/
│   │       ├── anthropic_client.py
│   │       └── cache.py          # Redis helpers
│   ├── alembic/                  # DB migrations
│   ├── tests/
│   ├── Dockerfile
│   └── pyproject.toml            # uv-managed dependencies
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx              # Homepage
│   │   ├── archive/page.tsx      # Archive
│   │   ├── paper/[id]/page.tsx   # Paper detail
│   │   └── trending/page.tsx
│   ├── components/
│   ├── lib/
│   │   └── api.ts                # API client
│   ├── public/
│   └── package.json
│
├── .github/
│   └── workflows/
│       ├── daily.yml
│       └── deploy.yml
│
├── docker-compose.yml
├── README.md                     # Auto-updated daily
└── .env.example
```

---

## 12. MVP Roadmap

### Phase 1 — Skeleton 

- [x] arXiv crawler (`cs.RO` + `cs.AI`)
- [x] Basic scoring (venue + recency only, no S2)
- [x] Manual explanation for 3 seed papers (validate schema)
- [x] PostgreSQL schema + Alembic migration
- [x] FastAPI `/api/papers/today` and `/api/papers` endpoints
- [x] Next.js homepage (daily paper) + archive page
- [x] Docker Compose local dev

### Phase 2 — Full Pipeline 

- [x] Semantic Scholar enrichment (citations)
- [x] Anthropic Claude explanation generation
- [x] Full 4-dimension scoring + anti-spam filters
- [x] Tag auto-assignment
- [x] Redis caching layer
- [x] GitHub Actions daily cron

### Phase 3 — Polish 

- [ ] GitHub README auto-update
- [ ] Frontend search + tag filter
- [ ] Sentry error tracking
- [ ] Trending page
- [ ] Deploy: Vercel + Railway

---

*RoboPapers — github.com/robopapers*