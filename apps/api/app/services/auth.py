from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db_session
from app.models.user import User

settings = get_settings()


def get_actor_user_id(
    db: Annotated[Session, Depends(get_db_session)],
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> uuid.UUID | None:
    if x_user_id:
        try:
            user_id = uuid.UUID(x_user_id)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid X-User-Id header") from exc

        user = db.scalar(select(User).where(User.id == user_id, User.is_active.is_(True)))
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        return user_id

    if settings.auth_bypass:
        default_user = db.scalar(select(User).where(User.email == settings.default_user_email))
        if default_user:
            return default_user.id

        first_user = db.scalar(select(User).where(User.is_active.is_(True)).limit(1))
        if first_user:
            return first_user.id

    return None


def get_current_user_id(
    actor_user_id: Annotated[uuid.UUID | None, Depends(get_actor_user_id)],
) -> uuid.UUID:
    if actor_user_id:
        return actor_user_id

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")


def require_job_token(x_job_token: Annotated[str | None, Header(alias="X-Job-Token")] = None) -> None:
    if not settings.job_runner_token:
        return

    if x_job_token != settings.job_runner_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid scheduler token")
