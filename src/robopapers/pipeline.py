from __future__ import annotations

from datetime import date
from pathlib import Path

from .classifier import classify_subfield
from .config import load_settings
from .discovery import enrich_with_impact, fetch_candidates, select_best_paper
from .storage import archive_paper, ensure_dirs, load_history, save_history, write_daily_digest
from .summarizer import summarize_paper


def run_daily(root_dir: Path, run_date: date | None = None) -> dict[str, str]:
    today = run_date or date.today()
    settings = load_settings(root_dir)
    ensure_dirs(settings.data_dir, settings.archives_dir, settings.daily_dir)

    history = load_history(settings.data_dir)
    candidates = fetch_candidates(settings.embodied_ai_keywords)
    candidates = enrich_with_impact(candidates)
    chosen = select_best_paper(candidates, excluded_ids=history, min_citations=settings.min_citation_count)

    if not chosen:
        raise RuntimeError("No candidate papers found from discovery sources.")

    subfield = classify_subfield(chosen)
    summary = summarize_paper(
        chosen,
        openai_api_key=settings.openai_api_key,
        openai_base_url=settings.openai_base_url,
        openai_model=settings.openai_model,
    )

    archive_paths = archive_paper(settings.archives_dir, today, subfield, chosen, summary)
    digest_path = write_daily_digest(settings.daily_dir, today, chosen, subfield, summary)

    history.add(chosen.paper_id)
    save_history(settings.data_dir, history)

    return {
        "paper_id": chosen.paper_id,
        "title": chosen.title,
        "subfield": subfield,
        "archive_json": archive_paths["json_path"],
        "archive_md": archive_paths["md_path"],
        "daily_digest": str(digest_path),
    }

