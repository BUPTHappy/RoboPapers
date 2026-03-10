from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.pipeline.runner import run_daily_pipeline

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


@router.post("/trigger")
def trigger_pipeline(
    db: Session = Depends(get_db),
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> dict:
    if x_api_key != settings.pipeline_api_key:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return run_daily_pipeline(db)

