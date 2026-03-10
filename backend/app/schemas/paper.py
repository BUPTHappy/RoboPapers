from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ExplanationOut(BaseModel):
    tldr: str | None = None
    problem: str | None = None
    key_idea: str | None = None
    method: str | None = None
    experiments: str | None = None
    limitations: str | None = None
    why_it_matters: str | None = None
    model_used: str | None = None

    model_config = ConfigDict(from_attributes=True)


class PaperOut(BaseModel):
    id: UUID
    arxiv_id: str
    title: str
    authors: list[str]
    abstract: str
    venue: str | None = None
    published_date: date | None = None
    url_arxiv: str | None = None
    url_pdf: str | None = None
    repo_url: str | None = None
    project_url: str | None = None
    demo_media_url: str | None = None
    tags: list[str]
    score: float | None = None
    citations: int = 0
    featured_date: date | None = None
    explanation: ExplanationOut | None = None

    model_config = ConfigDict(from_attributes=True)


class PaperListOut(BaseModel):
    total: int
    items: list[PaperOut]

