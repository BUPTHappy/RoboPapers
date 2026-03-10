from datetime import date
import math

VENUE_SCORES = {
    "CoRL": 10,
    "RSS": 10,
    "NeurIPS": 10,
    "CVPR": 9,
    "ICLR": 9,
    "ICML": 9,
    "ICRA": 8,
    "IROS": 8,
    "ECCV": 8,
    "ICCV": 8,
    "arXiv": 5,
}


def venue_score(venue: str | None) -> float:
    if not venue:
        return 0.4
    return VENUE_SCORES.get(venue, 4) / 10.0


def recency_score(published: date | None) -> float:
    if not published:
        return 0.5
    days_old = (date.today() - published).days
    if days_old <= 7:
        return 1.0
    if days_old <= 30:
        return 0.9
    if days_old <= 180:
        return 0.8
    if days_old <= 365:
        return 0.7
    return 0.5


def compute_phase1_score(venue: str | None, published: date | None) -> float:
    return 0.6 * venue_score(venue) + 0.4 * recency_score(published)


def citation_score(citations: int, max_citations: int) -> float:
    if max_citations <= 0:
        return 0.0
    return math.log10(citations + 1) / math.log10(max_citations + 1)


def popularity_score(title: str, abstract: str) -> float:
    text = f"{title} {abstract}".lower()
    trend_terms = [
        "vision-language-action",
        "vla",
        "diffusion",
        "foundation",
        "world model",
        "sim-to-real",
        "policy",
    ]
    hits = sum(1 for term in trend_terms if term in text)
    return min(1.0, hits / 4.0)


def apply_filters(papers: list[dict]) -> list[dict]:
    filtered: list[dict] = []
    for p in papers:
        title_lower = p["title"].lower()
        if any(kw in title_lower for kw in ["survey", "review", "workshop", "tutorial"]):
            p["score"] *= 0.5
        if len(p["abstract"].split()) < 40:
            continue
        filtered.append(p)
    return filtered


def apply_diversity_rules(papers: list[dict], recent_history: list[dict]) -> list[dict]:
    if len(recent_history) < 3:
        return papers
    last_3_tags = [set(p.get("tags", [])) for p in recent_history[-3:]]
    if len(last_3_tags[0]) == 0:
        return papers
    if all(last_3_tags[0] == tags for tags in last_3_tags):
        dominated = next(iter(last_3_tags[0]))
        return sorted(papers, key=lambda p: dominated not in set(p.get("tags", [])), reverse=True)
    return papers


def compute_phase2_score(
    venue: str | None,
    published: date | None,
    citations: int,
    max_citations: int,
    title: str,
    abstract: str,
) -> float:
    return (
        0.35 * venue_score(venue)
        + 0.25 * citation_score(citations, max_citations)
        + 0.25 * recency_score(published)
        + 0.15 * popularity_score(title, abstract)
    )

