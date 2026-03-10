from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Paper:
    paper_id: str
    title: str
    abstract: str
    authors: list[str]
    url: str
    published_at: datetime
    venue: str | None = None
    citation_count: int = 0
    influential_citation_count: int = 0
    score: float = 0.0

    def as_dict(self) -> dict[str, Any]:
        return {
            "paper_id": self.paper_id,
            "title": self.title,
            "abstract": self.abstract,
            "authors": self.authors,
            "url": self.url,
            "published_at": self.published_at.isoformat(),
            "venue": self.venue,
            "citation_count": self.citation_count,
            "influential_citation_count": self.influential_citation_count,
            "score": self.score,
        }


@dataclass
class StructuredSummary:
    contribution: str
    method: str
    experiments: str
    limitations: str
    why_it_matters: str
    tags: list[str] = field(default_factory=list)
    confidence: str = "medium"

    def as_dict(self) -> dict[str, Any]:
        return {
            "contribution": self.contribution,
            "method": self.method,
            "experiments": self.experiments,
            "limitations": self.limitations,
            "why_it_matters": self.why_it_matters,
            "tags": self.tags,
            "confidence": self.confidence,
        }

