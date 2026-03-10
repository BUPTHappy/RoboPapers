from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.models.paper import Explanation, Paper
from app.schemas.paper import PaperListOut, PaperOut
from app.services.anthropic_client import generate_explanation
from app.services.cache import CACHE_KEYS, cache_delete_prefix, cache_get_json, cache_set_json
from app.services.paper_links import discover_paper_links

router = APIRouter(prefix="/api/papers", tags=["papers"])


def _hydrate_links(db: Session, paper: Paper) -> None:
    if paper.repo_url and paper.project_url and paper.demo_media_url:
        return
    links = discover_paper_links(paper.arxiv_id)
    changed = False
    if not paper.repo_url and links.get("repo_url"):
        paper.repo_url = links["repo_url"]
        changed = True
    if not paper.project_url and links.get("project_url"):
        paper.project_url = links["project_url"]
        changed = True
    if not paper.demo_media_url and links.get("demo_media_url"):
        paper.demo_media_url = links["demo_media_url"]
        changed = True
    if changed:
        db.add(paper)
        db.commit()
        db.refresh(paper)


@router.get("/today", response_model=PaperOut)
def get_today_paper(db: Session = Depends(get_db)) -> Paper:
    cached = cache_get_json(CACHE_KEYS["today"])
    if cached:
        return cached

    paper = (
        db.query(Paper)
        .options(joinedload(Paper.explanation))
        .filter(Paper.featured_date.is_not(None))
        .order_by(desc(Paper.featured_date))
        .first()
    )
    if not paper:
        paper = db.query(Paper).options(joinedload(Paper.explanation)).order_by(desc(Paper.score)).first()
    if not paper:
        raise HTTPException(status_code=404, detail="No papers found")

    _hydrate_links(db, paper)
    payload = jsonable_encoder(PaperOut.model_validate(paper))
    cache_set_json(CACHE_KEYS["today"], payload, ttl_sec=3600)
    return payload


@router.get("", response_model=PaperListOut)
def list_papers(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    tag: str | None = Query(None),
    db: Session = Depends(get_db),
) -> PaperListOut:
    cache_key = CACHE_KEYS["archive_page"].format(n=page, tag=tag or "all")
    cached = cache_get_json(cache_key)
    if cached:
        return cached

    q = db.query(Paper).options(joinedload(Paper.explanation))
    if tag:
        q = q.filter(Paper.tags.any(tag))
    total = q.count()
    items = q.order_by(desc(Paper.featured_date), desc(Paper.score)).offset((page - 1) * size).limit(size).all()
    for item in items:
        _hydrate_links(db, item)
    payload = jsonable_encoder(PaperListOut(total=total, items=items))
    cache_set_json(cache_key, payload, ttl_sec=3600)
    return payload


@router.post("/{paper_id}/explain", response_model=PaperOut)
def regenerate_explanation(paper_id: str, db: Session = Depends(get_db)) -> PaperOut:
    paper = db.query(Paper).options(joinedload(Paper.explanation)).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    payload = {
        "title": paper.title,
        "venue": paper.venue or "arXiv",
        "authors": paper.authors,
        "abstract": paper.abstract,
    }
    explanation_payload, model_used = generate_explanation(payload)

    explanation = paper.explanation
    if not explanation:
        explanation = Explanation(paper_id=paper.id)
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
    db.refresh(paper)

    cache_delete_prefix("papers:")
    cache_delete_prefix("tags:")
    return PaperOut.model_validate(paper)

