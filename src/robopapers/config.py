from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


@dataclass
class Settings:
    root_dir: Path
    data_dir: Path
    archives_dir: Path
    daily_dir: Path
    openai_api_key: str | None
    openai_base_url: str
    openai_model: str
    embodied_ai_keywords: list[str]
    min_citation_count: int


def load_settings(root_dir: Path) -> Settings:
    _load_env_file(root_dir / ".env")

    data_dir = root_dir / "data"
    archives_dir = data_dir / "archives"
    daily_dir = data_dir / "daily"

    keywords = os.getenv(
        "EMBODIED_AI_KEYWORDS",
        "embodied ai,robot learning,vision-language-action,robot manipulation,robot navigation,sim2real",
    )
    parsed_keywords = [k.strip() for k in keywords.split(",") if k.strip()]

    return Settings(
        root_dir=root_dir,
        data_dir=data_dir,
        archives_dir=archives_dir,
        daily_dir=daily_dir,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        embodied_ai_keywords=parsed_keywords,
        min_citation_count=int(os.getenv("MIN_CITATION_COUNT", "10")),
    )

