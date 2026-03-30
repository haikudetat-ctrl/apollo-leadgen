from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.schemas.job import JobRunOut
from app.services.auth import get_actor_user_id, require_job_token
from app.services.jobs import list_jobs, run_apollo_import, run_daily_digest, run_score_leads

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[JobRunOut])
def get_jobs(
    db: Annotated[Session, Depends(get_db_session)],
    limit: int = Query(default=50, ge=1, le=200),
) -> list[JobRunOut]:
    return list_jobs(db, limit=limit)


@router.post("/run/apollo-import", response_model=JobRunOut)
def run_apollo_import_job(
    db: Annotated[Session, Depends(get_db_session)],
    actor_user_id: Annotated[uuid.UUID | None, Depends(get_actor_user_id)],
    _: Annotated[None, Depends(require_job_token)],
) -> JobRunOut:
    return run_apollo_import(db, actor_user_id=actor_user_id)


@router.post("/run/score-leads", response_model=JobRunOut)
def run_score_leads_job(
    db: Annotated[Session, Depends(get_db_session)],
    actor_user_id: Annotated[uuid.UUID | None, Depends(get_actor_user_id)],
    _: Annotated[None, Depends(require_job_token)],
) -> JobRunOut:
    return run_score_leads(db, actor_user_id=actor_user_id)


@router.post("/run/daily-digest", response_model=JobRunOut)
def run_daily_digest_job(
    db: Annotated[Session, Depends(get_db_session)],
    actor_user_id: Annotated[uuid.UUID | None, Depends(get_actor_user_id)],
    _: Annotated[None, Depends(require_job_token)],
) -> JobRunOut:
    return run_daily_digest(db, actor_user_id=actor_user_id)
