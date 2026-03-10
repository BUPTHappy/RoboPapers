from __future__ import annotations

import json
import ssl
from typing import Any
from urllib.request import Request, urlopen

from .models import Paper, StructuredSummary


def _open_url(req: Request, timeout_sec: int):
    try:
        return urlopen(req, timeout=timeout_sec)
    except Exception as exc:
        reason = getattr(exc, "reason", None)
        ssl_error = isinstance(exc, ssl.SSLCertVerificationError) or isinstance(reason, ssl.SSLCertVerificationError)
        if not ssl_error:
            raise
        insecure_ctx = ssl._create_unverified_context()
        return urlopen(req, timeout=timeout_sec, context=insecure_ctx)


def _fallback_summary(paper: Paper) -> StructuredSummary:
    return StructuredSummary(
        contribution=f"The paper proposes a new approach in embodied AI: {paper.title}.",
        method=f"Core method is inferred from abstract: {paper.abstract[:280]}...",
        experiments="The paper reports empirical validation; inspect the full text for benchmark details.",
        limitations="Potential limitations are not fully extracted without full-paper parsing.",
        why_it_matters="It may influence robotics policy learning, generalization, and real-world deployment.",
        tags=["embodied-ai", "auto-generated"],
        confidence="low",
    )


def _build_prompt(paper: Paper) -> str:
    return (
        "You are an Embodied AI research analyst. "
        "Given a paper title and abstract, return strict JSON with keys: "
        "contribution, method, experiments, limitations, why_it_matters, tags, confidence. "
        "Use concise and factual language; confidence must be one of low/medium/high.\n\n"
        f"Title: {paper.title}\n"
        f"Authors: {', '.join(paper.authors)}\n"
        f"Abstract: {paper.abstract}\n"
    )


def _call_openai_chat(
    api_key: str,
    base_url: str,
    model: str,
    prompt: str,
    timeout_sec: int = 25,
) -> dict[str, Any] | None:
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "User-Agent": "RoboPapers/0.1"}
    payload = {
        "model": model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": "You produce high-quality structured research summaries."},
            {"role": "user", "content": prompt},
        ],
    }

    try:
        req = Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        with _open_url(req, timeout_sec=timeout_sec) as resp:
            text = json.loads(resp.read().decode("utf-8", errors="ignore"))["choices"][0]["message"]["content"]
        return json.loads(text)
    except Exception:
        return None


def summarize_paper(
    paper: Paper,
    openai_api_key: str | None,
    openai_base_url: str,
    openai_model: str,
) -> StructuredSummary:
    if not openai_api_key:
        return _fallback_summary(paper)

    data = _call_openai_chat(
        api_key=openai_api_key,
        base_url=openai_base_url,
        model=openai_model,
        prompt=_build_prompt(paper),
    )
    if not data:
        return _fallback_summary(paper)

    return StructuredSummary(
        contribution=str(data.get("contribution", "")).strip() or "N/A",
        method=str(data.get("method", "")).strip() or "N/A",
        experiments=str(data.get("experiments", "")).strip() or "N/A",
        limitations=str(data.get("limitations", "")).strip() or "N/A",
        why_it_matters=str(data.get("why_it_matters", "")).strip() or "N/A",
        tags=[str(t).strip() for t in data.get("tags", []) if str(t).strip()],
        confidence=str(data.get("confidence", "medium")).lower(),
    )

