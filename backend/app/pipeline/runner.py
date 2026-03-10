from __future__ import annotations

import asyncio
from datetime import date, datetime, timedelta

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.models.paper import Explanation, Paper
from app.config import settings
from app.pipeline.crawler import crawl_arxiv
from app.pipeline.enricher import enrich_many
from app.pipeline.github_updater import update_readme
from app.pipeline.scorer import apply_diversity_rules, apply_filters, compute_phase2_score
from app.pipeline.tagger import assign_tags
from app.services.paper_links import discover_paper_links
from app.services.anthropic_client import generate_explanation
from app.services.cache import cache_delete_prefix
from app.services.seeds import manual_seed_papers


def _normalize_published(p: dict) -> date | None:
    raw = p.get("published_date")
    if isinstance(raw, date):
        return raw
    if isinstance(raw, str) and raw:
        return datetime.fromisoformat(raw).date()
    return None


def _upsert_paper(db: Session, data: dict) -> Paper:
    paper = db.query(Paper).filter(Paper.arxiv_id == data["arxiv_id"]).first()
    if not paper:
        paper = Paper(arxiv_id=data["arxiv_id"], title=data["title"], authors=data["authors"], abstract=data["abstract"])
        db.add(paper)

    paper.title = data["title"]
    paper.authors = data["authors"]
    paper.abstract = data["abstract"]
    paper.venue = data.get("venue") or "arXiv"
    paper.published_date = _normalize_published(data)
    paper.url_arxiv = data.get("url_arxiv")
    paper.url_pdf = data.get("url_pdf")
    paper.repo_url = data.get("repo_url")
    paper.project_url = data.get("project_url")
    paper.demo_media_url = data.get("demo_media_url")
    paper.tags = data.get("tags", [])
    paper.score = float(data.get("score", 0.0))
    paper.citations = int(data.get("citations", 0))
    return paper


def run_daily_pipeline(db: Session) -> dict:
    since = date.today() - timedelta(days=30)
    try:
        crawled = crawl_arxiv(since=since, max_results=120)
    except Exception:
        crawled = []
    if not crawled:
        crawled = manual_seed_papers()

    papers = asyncio.run(enrich_many(crawled))
    for p in papers:
        p["tags"] = assign_tags(p["title"], p["abstract"])
        p["published_date"] = p.get("published_date")
        p["citations"] = int(p.get("citations", 0))
        links = discover_paper_links(p["arxiv_id"])
        p["repo_url"] = links.get("repo_url")
        p["project_url"] = links.get("project_url")
        p["demo_media_url"] = links.get("demo_media_url")

    max_citations = max((p.get("citations", 0) for p in papers), default=0)
    for p in papers:
        p["score"] = compute_phase2_score(
            venue=p.get("venue"),
            published=_normalize_published(p),
            citations=int(p.get("citations", 0)),
            max_citations=max_citations,
            title=p["title"],
            abstract=p["abstract"],
        )

    papers = apply_filters(papers)
    recent = (
        db.query(Paper)
        .filter(Paper.featured_date.is_not(None))
        .order_by(desc(Paper.featured_date))
        .limit(3)
        .all()
    )
    recent_history = [{"tags": p.tags} for p in reversed(recent)]
    papers = apply_diversity_rules(papers, recent_history)
    papers.sort(key=lambda p: p["score"], reverse=True)
    selected = papers[0]

    selected_paper = _upsert_paper(db, selected)
    selected_paper.featured_date = date.today()
    db.flush()

    explanation_payload, model_used = generate_explanation(selected)
    explanation = db.query(Explanation).filter(Explanation.paper_id == selected_paper.id).first()
    if not explanation:
        explanation = Explanation(paper_id=selected_paper.id)
        db.add(explanation)

    explanation.tldr = explanation_payload.get("tldr")
    explanation.problem = explanation_payload.get("problem")
    explanation.key_idea = explanation_payload.get("key_idea")
    explanation.method = explanation_payload.get("method")
    explanation.experiments = explanation_payload.get("experiments")
    explanation.limitations = explanation_payload.get("limitations")
    explanation.why_it_matters = explanation_payload.get("why_it_matters")
    explanation.model_used = model_used
    explanation.reviewed = model_used != "manual-fallback"

    db.commit()

    if settings.gh_pat and settings.github_repo:
        try:
            asyncio.run(update_readme(selected, explanation_payload, token=settings.gh_pat, repo=settings.github_repo))
        except Exception:
            pass

    cache_delete_prefix("papers:")
    cache_delete_prefix("tags:")

    return {
        "status": "ok",
        "selected": {
            "arxiv_id": selected_paper.arxiv_id,
            "title": selected_paper.title,
            "score": selected_paper.score,
            "tags": selected_paper.tags,
            "model_used": model_used,
        },
    }

