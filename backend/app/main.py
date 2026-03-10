from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
import time

from app.api.health import router as health_router
from app.api.papers import router as papers_router
from app.api.pipeline import router as pipeline_router
from app.db import Base, engine, SessionLocal
from app.services.bootstrap import seed_if_empty

app = FastAPI(title="RoboPapers API", version="0.1.0")

app.include_router(health_router)
app.include_router(papers_router)
app.include_router(pipeline_router)


def wait_for_db(max_attempts: int = 20, delay_sec: float = 1.5) -> None:
    last_error: Exception | None = None
    for _ in range(max_attempts):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return
        except OperationalError as exc:
            last_error = exc
            time.sleep(delay_sec)
    if last_error:
        raise last_error


def ensure_schema_compatibility() -> None:
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE papers ADD COLUMN IF NOT EXISTS repo_url VARCHAR(255)"))
        conn.execute(text("ALTER TABLE papers ADD COLUMN IF NOT EXISTS project_url VARCHAR(255)"))
        conn.execute(text("ALTER TABLE papers ADD COLUMN IF NOT EXISTS demo_media_url VARCHAR(500)"))


@app.on_event("startup")
def startup() -> None:
    wait_for_db()
    Base.metadata.create_all(bind=engine)
    ensure_schema_compatibility()
    with SessionLocal() as db:
        seed_if_empty(db)

