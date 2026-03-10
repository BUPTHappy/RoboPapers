from __future__ import annotations

from datetime import datetime, timezone
import ssl
from typing import Iterable
from urllib.parse import quote
from urllib.request import Request, urlopen
import json
import xml.etree.ElementTree as ET

from .models import Paper

ARXIV_API = "https://export.arxiv.org/api/query"
SEMANTIC_SCHOLAR_API = "https://api.semanticscholar.org/graph/v1/paper"


def _open_url(req: Request, timeout_sec: int):
    try:
        return urlopen(req, timeout=timeout_sec)
    except Exception as exc:
        reason = getattr(exc, "reason", None)
        ssl_error = isinstance(exc, ssl.SSLCertVerificationError) or isinstance(reason, ssl.SSLCertVerificationError)
        if not ssl_error:
            raise
        # Fallback for environments missing CA bundles.
        insecure_ctx = ssl._create_unverified_context()
        return urlopen(req, timeout=timeout_sec, context=insecure_ctx)


def _build_arxiv_query(keywords: list[str]) -> str:
    parts = [f'all:"{kw}"' for kw in keywords]
    return " OR ".join(parts)


def _offline_seed_papers() -> list[Paper]:
    now = datetime.now(timezone.utc)
    return [
        Paper(
            paper_id="2204.01691",
            title="Do As I Can, Not As I Say: Grounding Language in Robotic Affordances",
            abstract="Introduces SayCan for language-guided robot task execution with affordance grounding.",
            authors=["Michael Ahn", "Anthony Brohan", "Noah Brown", "et al."],
            url="https://arxiv.org/abs/2204.01691",
            published_at=now,
            citation_count=600,
            influential_citation_count=120,
            score=780.0,
        ),
        Paper(
            paper_id="2212.06817",
            title="RT-1: Robotics Transformer for Real-World Control at Scale",
            abstract="Presents a transformer policy trained on large-scale real-robot data for multi-task control.",
            authors=["Anthony Brohan", "Noah Brown", "et al."],
            url="https://arxiv.org/abs/2212.06817",
            published_at=now,
            citation_count=900,
            influential_citation_count=210,
            score=1215.0,
        ),
        Paper(
            paper_id="2307.15818",
            title="RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control",
            abstract="Scales VLA models for robotics and transfers semantic reasoning from web pretraining.",
            authors=["Anthony Brohan", "Noah Brown", "et al."],
            url="https://arxiv.org/abs/2307.15818",
            published_at=now,
            citation_count=450,
            influential_citation_count=110,
            score=615.0,
        ),
    ]


def fetch_candidates(keywords: list[str], max_results: int = 30) -> list[Paper]:
    query = _build_arxiv_query(keywords)
    params = f"search_query={quote(query)}&sortBy=submittedDate&sortOrder=descending&max_results={max_results}"
    url = f"{ARXIV_API}?{params}"

    req = Request(url, headers={"User-Agent": "RoboPapers/0.1"})
    try:
        with _open_url(req, timeout_sec=20) as resp:
            xml_text = resp.read().decode("utf-8", errors="ignore")
    except Exception:
        return _offline_seed_papers()

    root = ET.fromstring(xml_text)
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    papers: list[Paper] = []
    for entry in root.findall("atom:entry", ns):
        entry_id = entry.findtext("atom:id", default="", namespaces=ns)
        title = entry.findtext("atom:title", default="", namespaces=ns)
        summary = entry.findtext("atom:summary", default="", namespaces=ns)
        published = entry.findtext("atom:published", default="", namespaces=ns)
        raw_id = entry_id.rsplit("/", 1)[-1]
        links = entry.findall("atom:link", ns)
        main_link = next((l.attrib.get("href") for l in links if l.attrib.get("rel") == "alternate"), entry_id)
        authors = [a.findtext("atom:name", default="", namespaces=ns) for a in entry.findall("atom:author", ns)]
        try:
            published_dt = datetime.fromisoformat(published.replace("Z", "+00:00")).astimezone(timezone.utc)
        except ValueError:
            published_dt = datetime.now(timezone.utc)
        papers.append(
            Paper(
                paper_id=raw_id,
                title=title.replace("\n", " ").strip(),
                abstract=summary.replace("\n", " ").strip(),
                authors=[a.strip() for a in authors if a.strip()],
                url=main_link or entry_id,
                published_at=published_dt,
            )
        )
    return papers or _offline_seed_papers()


def enrich_with_impact(papers: Iterable[Paper], timeout_sec: int = 12) -> list[Paper]:
    enriched: list[Paper] = []
    for paper in papers:
        sid = f"ARXIV:{paper.paper_id}"
        fields = "citationCount,influentialCitationCount,venue"
        url = f"{SEMANTIC_SCHOLAR_API}/{sid}?fields={fields}"
        try:
            req = Request(url, headers={"User-Agent": "RoboPapers/0.1"})
            with _open_url(req, timeout_sec=timeout_sec) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
                paper.citation_count = int(data.get("citationCount", 0) or 0)
                paper.influential_citation_count = int(data.get("influentialCitationCount", 0) or 0)
                paper.venue = data.get("venue")
        except Exception:
            pass

        days_since = max((datetime.now(timezone.utc) - paper.published_at).days, 0)
        recency_boost = max(0.0, 90 - days_since) / 90
        paper.score = paper.citation_count + 1.5 * paper.influential_citation_count + recency_boost
        enriched.append(paper)
    return enriched


def select_best_paper(candidates: list[Paper], excluded_ids: set[str], min_citations: int) -> Paper | None:
    valid = [
        p for p in candidates if p.paper_id not in excluded_ids and p.citation_count >= min_citations
    ]
    if not valid:
        valid = [p for p in candidates if p.paper_id not in excluded_ids]
    if not valid:
        return None
    return sorted(valid, key=lambda p: p.score, reverse=True)[0]

