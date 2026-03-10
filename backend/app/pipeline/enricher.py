from __future__ import annotations

import asyncio

import httpx

S2_API = "https://api.semanticscholar.org/graph/v1/paper"
FIELDS = "citationCount,venue,year,paperId"


async def enrich_paper(arxiv_id: str, client: httpx.AsyncClient) -> dict:
    url = f"{S2_API}/arXiv:{arxiv_id}"
    try:
        r = await client.get(url, params={"fields": FIELDS}, timeout=12)
        if r.status_code != 200:
            return {}
        data = r.json()
        return {
            "citations": int(data.get("citationCount", 0) or 0),
            "venue": data.get("venue") or "",
            "s2_paper_id": data.get("paperId") or "",
        }
    except Exception:
        return {}


async def enrich_many(papers: list[dict], concurrency: int = 10) -> list[dict]:
    sem = asyncio.Semaphore(concurrency)

    async with httpx.AsyncClient(headers={"User-Agent": "RoboPapers/phase2"}) as client:
        async def run_one(paper: dict) -> None:
            async with sem:
                info = await enrich_paper(paper["arxiv_id"], client)
                if info:
                    paper["citations"] = info["citations"]
                    if info["venue"]:
                        paper["venue"] = info["venue"]
                await asyncio.sleep(0.08)

        await asyncio.gather(*(run_one(p) for p in papers))
    return papers

