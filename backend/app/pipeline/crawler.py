from __future__ import annotations

from datetime import date
import xml.etree.ElementTree as ET
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ARXIV_API = "https://export.arxiv.org/api/query"
CATEGORIES = ["cs.RO", "cs.AI"]


def _parse_entry(entry: ET.Element) -> dict:
    ns = "{http://www.w3.org/2005/Atom}"
    arxiv_id = entry.findtext(f"{ns}id", "").split("/")[-1]
    title = (entry.findtext(f"{ns}title", "") or "").replace("\n", " ").strip()
    abstract = (entry.findtext(f"{ns}summary", "") or "").replace("\n", " ").strip()
    published = (entry.findtext(f"{ns}published", "") or "")[:10]
    authors = [
        (author.findtext(f"{ns}name", "") or "").strip()
        for author in entry.findall(f"{ns}author")
        if (author.findtext(f"{ns}name", "") or "").strip()
    ]
    return {
        "arxiv_id": arxiv_id,
        "title": title,
        "authors": authors,
        "abstract": abstract,
        "published_date": published,
        "url_arxiv": f"https://arxiv.org/abs/{arxiv_id}",
        "url_pdf": f"https://arxiv.org/pdf/{arxiv_id}.pdf",
        "venue": "arXiv",
    }


def crawl_arxiv(since: date, max_results: int = 100) -> list[dict]:
    papers: dict[str, dict] = {}
    for cat in CATEGORIES:
        query = urlencode(
            {
                "search_query": f"cat:{cat}",
                "start": 0,
                "max_results": max_results,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            }
        )
        req = Request(f"{ARXIV_API}?{query}", headers={"User-Agent": "RoboPapers-Phase1/0.1"})
        with urlopen(req, timeout=20) as resp:
            root = ET.fromstring(resp.read().decode("utf-8", errors="ignore"))

        for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
            parsed = _parse_entry(entry)
            if parsed["published_date"] < str(since):
                break
            papers[parsed["arxiv_id"]] = parsed
    return list(papers.values())

