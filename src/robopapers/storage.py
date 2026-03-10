from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from .models import Paper, StructuredSummary

HISTORY_FILE = "history.json"


def ensure_dirs(*dirs: Path) -> None:
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)


def load_history(data_dir: Path) -> set[str]:
    path = data_dir / HISTORY_FILE
    if not path.exists():
        return set()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return set(raw.get("paper_ids", []))
    except json.JSONDecodeError:
        return set()


def save_history(data_dir: Path, ids: set[str]) -> None:
    path = data_dir / HISTORY_FILE
    path.write_text(json.dumps({"paper_ids": sorted(ids)}, ensure_ascii=False, indent=2), encoding="utf-8")


def _slugify(text: str) -> str:
    out = []
    for c in text.lower():
        if c.isalnum():
            out.append(c)
        elif c in {" ", "-", "_"}:
            out.append("-")
    slug = "".join(out)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")[:80] or "paper"


def archive_paper(
    archives_dir: Path,
    run_date: date,
    subfield: str,
    paper: Paper,
    summary: StructuredSummary,
) -> dict[str, Any]:
    target_dir = archives_dir / subfield / str(run_date.year)
    ensure_dirs(target_dir)

    basename = f"{run_date.isoformat()}_{_slugify(paper.title)}"
    json_path = target_dir / f"{basename}.json"
    md_path = target_dir / f"{basename}.md"

    data = {
        "date": run_date.isoformat(),
        "subfield": subfield,
        "paper": paper.as_dict(),
        "summary": summary.as_dict(),
    }
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    md = f"""# {paper.title}

- Date: {run_date.isoformat()}
- Subfield: {subfield}
- Authors: {", ".join(paper.authors)}
- URL: {paper.url}
- Citations: {paper.citation_count} (influential: {paper.influential_citation_count})

## Contribution
{summary.contribution}

## Method
{summary.method}

## Experiments
{summary.experiments}

## Limitations
{summary.limitations}

## Why It Matters
{summary.why_it_matters}

## Tags
{", ".join(summary.tags) if summary.tags else "N/A"}
"""
    md_path.write_text(md, encoding="utf-8")

    return {"json_path": str(json_path), "md_path": str(md_path)}


def write_daily_digest(
    daily_dir: Path,
    run_date: date,
    paper: Paper,
    subfield: str,
    summary: StructuredSummary,
) -> Path:
    ensure_dirs(daily_dir)
    digest_path = daily_dir / f"{run_date.isoformat()}.md"
    digest = f"""# RoboPapers Daily ({run_date.isoformat()})

## Picked Paper
- **Title:** {paper.title}
- **Subfield:** {subfield}
- **Authors:** {", ".join(paper.authors)}
- **URL:** {paper.url}
- **Impact:** citations={paper.citation_count}, influential={paper.influential_citation_count}

## Structured Insight
- **Contribution:** {summary.contribution}
- **Method:** {summary.method}
- **Experiments:** {summary.experiments}
- **Limitations:** {summary.limitations}
- **Why it matters:** {summary.why_it_matters}
"""
    digest_path.write_text(digest, encoding="utf-8")
    return digest_path

