from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from clients import ApolloClient
from prompts import build_score_explanation_prompt, fallback_explanation
from scoring import ScoreInput, score_lead

from app.core.config import get_settings
from app.models.enums import ActivityType, JobRunStatus, JobType, PipelineStatus, Vertical
from app.models.job_run import JobRun
from app.models.lead import Lead
from app.models.lead_activity import LeadActivity
from app.models.lead_pipeline import LeadPipeline
from app.models.lead_score import LeadScore
from app.services.normalization import (
    derive_pain_signal_tags,
    normalize_domain,
    normalize_email,
    normalize_pain_signal_tags,
    normalize_phone,
)
from app.services.pipeline import compute_stale_at

settings = get_settings()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _start_job_step(db: Session, *, job_type: JobType, step: str, actor_user_id: uuid.UUID | None) -> JobRun:
    job = JobRun(
        job_type=job_type,
        step=step,
        status=JobRunStatus.RUNNING,
        triggered_by_user_id=actor_user_id,
        started_at=utcnow(),
        details={"event": "start", "step": step},
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def _finish_job_step(
    db: Session,
    *,
    job: JobRun,
    success: bool,
    details: dict,
    error_text: str | None = None,
) -> JobRun:
    job.status = JobRunStatus.SUCCESS if success else JobRunStatus.FAILED
    job.ended_at = utcnow()
    job.details = {"event": "completed", "step": job.step, **details}
    job.error_text = f"step={job.step}: {error_text}" if error_text else None
    db.commit()
    db.refresh(job)
    return job


def list_jobs(db: Session, limit: int = 50) -> list[JobRun]:
    return db.scalars(select(JobRun).order_by(JobRun.created_at.desc()).limit(limit)).all()


def _llm_generate_outputs(_prompt: str) -> tuple[str, str, str]:
    raise RuntimeError("LLM provider not configured")


def _compute_pain_signal_tags(payload: dict, vertical: str) -> list[str]:
    payload_tags = payload.get("pain_signal_tags") if isinstance(payload.get("pain_signal_tags"), list) else []
    derived_tags = derive_pain_signal_tags(
        has_website=bool(payload.get("website")),
        has_phone=bool(normalize_phone(payload.get("phone"))),
        has_email=bool(normalize_email(payload.get("email"))),
        vertical=vertical,
        employee_count=payload.get("employee_count"),
    )
    return normalize_pain_signal_tags([*payload_tags, *derived_tags])


def run_apollo_import(db: Session, actor_user_id: uuid.UUID | None) -> JobRun:
    import_job = _start_job_step(db, job_type=JobType.APOLLO_IMPORT, step="apollo_import", actor_user_id=actor_user_id)
    imported = 0
    updated = 0
    duplicates = 0

    try:
        client = ApolloClient(api_key=settings.apollo_api_key)

        for vertical in (Vertical.ROOFING, Vertical.RESTAURANTS):
            records = client.search_leads(vertical=vertical.value, limit=100)

            for payload in records:
                normalized_email = normalize_email(payload.get("email"))
                normalized_phone = normalize_phone(payload.get("phone"))
                normalized_domain = normalize_domain(payload.get("website"), normalized_email)
                company_name = (payload.get("company_name") or "").strip()
                pain_signal_tags = _compute_pain_signal_tags(payload, vertical.value)

                existing = None
                if payload.get("apollo_id"):
                    existing = db.scalar(select(Lead).where(Lead.apollo_id == payload["apollo_id"]))

                if not existing and normalized_domain and company_name:
                    existing = db.scalar(
                        select(Lead).where(
                            Lead.normalized_domain == normalized_domain,
                            func.lower(Lead.company_name) == company_name.lower(),
                        )
                    )

                if existing:
                    before = (existing.email, existing.phone, existing.website)
                    existing.contact_name = payload.get("contact_name") or existing.contact_name
                    existing.email = normalized_email or existing.email
                    existing.phone = payload.get("phone") or existing.phone
                    existing.website = payload.get("website") or existing.website
                    existing.city = payload.get("city") or existing.city
                    existing.state = payload.get("state") or existing.state
                    existing.country = payload.get("country") or existing.country
                    existing.employee_count = payload.get("employee_count") or existing.employee_count
                    existing.annual_revenue = payload.get("annual_revenue") or existing.annual_revenue
                    existing.normalized_phone = normalized_phone or existing.normalized_phone
                    existing.normalized_domain = normalized_domain or existing.normalized_domain
                    existing.raw_payload = payload
                    existing.pain_signal_tags = normalize_pain_signal_tags([*(existing.pain_signal_tags or []), *pain_signal_tags])

                    after = (existing.email, existing.phone, existing.website)
                    if before == after:
                        duplicates += 1
                    else:
                        updated += 1
                    continue

                lead = Lead(
                    apollo_id=payload.get("apollo_id"),
                    vertical=vertical,
                    company_name=company_name,
                    contact_name=payload.get("contact_name"),
                    email=normalized_email,
                    phone=payload.get("phone"),
                    website=payload.get("website"),
                    city=payload.get("city"),
                    state=payload.get("state"),
                    country=payload.get("country"),
                    normalized_domain=normalized_domain,
                    normalized_phone=normalized_phone,
                    employee_count=payload.get("employee_count"),
                    annual_revenue=payload.get("annual_revenue"),
                    pain_signal_tags=pain_signal_tags,
                    raw_payload=payload,
                )
                db.add(lead)
                db.flush()

                db.add(
                    LeadPipeline(
                        lead_id=lead.id,
                        status=PipelineStatus.NEW,
                        stale_at=compute_stale_at(PipelineStatus.NEW),
                        updated_by_user_id=actor_user_id,
                        status_reason="Imported from Apollo",
                    )
                )
                db.add(
                    LeadActivity(
                        lead_id=lead.id,
                        user_id=actor_user_id,
                        activity_type=ActivityType.IMPORT,
                        message="Lead imported from Apollo",
                        meta={"apollo_id": payload.get("apollo_id")},
                    )
                )
                imported += 1

        db.commit()
        _finish_job_step(
            db,
            job=import_job,
            success=True,
            details={"imported": imported, "updated": updated, "duplicates": duplicates},
        )
    except Exception as exc:  # pragma: no cover
        db.rollback()
        return _finish_job_step(
            db,
            job=import_job,
            success=False,
            details={"imported": imported, "updated": updated, "duplicates": duplicates},
            error_text=str(exc),
        )

    enrichment_job = _start_job_step(db, job_type=JobType.APOLLO_IMPORT, step="enrichment", actor_user_id=actor_user_id)
    enriched = 0

    try:
        leads = db.scalars(select(Lead)).all()
        for lead in leads:
            derived_tags = derive_pain_signal_tags(
                has_website=bool(lead.website),
                has_phone=bool(lead.normalized_phone or lead.phone),
                has_email=bool(lead.email),
                vertical=lead.vertical.value,
                employee_count=lead.employee_count,
            )
            normalized = normalize_pain_signal_tags([*(lead.pain_signal_tags or []), *derived_tags])
            if normalized != (lead.pain_signal_tags or []):
                lead.pain_signal_tags = normalized
                enriched += 1

        db.commit()
        return _finish_job_step(db, job=enrichment_job, success=True, details={"enriched": enriched})
    except Exception as exc:  # pragma: no cover
        db.rollback()
        return _finish_job_step(db, job=enrichment_job, success=False, details={"enriched": enriched}, error_text=str(exc))


def run_score_leads(db: Session, actor_user_id: uuid.UUID | None) -> JobRun:
    scoring_job = _start_job_step(db, job_type=JobType.SCORE_LEADS, step="scoring", actor_user_id=actor_user_id)
    scored_ids: list[uuid.UUID] = []

    try:
        leads = db.scalars(select(Lead)).all()
        for lead in leads:
            score = score_lead(
                ScoreInput(
                    vertical=lead.vertical.value,
                    employee_count=lead.employee_count,
                    annual_revenue=lead.annual_revenue,
                    has_website=bool(lead.website),
                    has_phone=bool(lead.normalized_phone or lead.phone),
                    has_email=bool(lead.email),
                    city=lead.city,
                    email_domain=lead.normalized_domain,
                )
            )

            score_row = LeadScore(
                lead_id=lead.id,
                score_version="v1",
                score_total=score.total,
                score_grade=score.grade,
                score_breakdown={
                    "segment_fit": score.breakdown.segment_fit,
                    "revenue_fit": score.breakdown.revenue_fit,
                    "contactability": score.breakdown.contactability,
                    "digital_presence": score.breakdown.digital_presence,
                    "geo_fit": score.breakdown.geo_fit,
                },
            )
            db.add(score_row)
            db.flush()
            scored_ids.append(score_row.id)

            db.add(
                LeadActivity(
                    lead_id=lead.id,
                    user_id=actor_user_id,
                    activity_type=ActivityType.SCORE,
                    message=f"Deterministic score calculated: {score.total}/100 ({score.grade})",
                    meta={"reasons": score.reasons},
                )
            )

        db.commit()
        _finish_job_step(db, job=scoring_job, success=True, details={"scored": len(scored_ids)})
    except Exception as exc:  # pragma: no cover
        db.rollback()
        return _finish_job_step(db, job=scoring_job, success=False, details={"scored": len(scored_ids)}, error_text=str(exc))

    explanation_job = _start_job_step(db, job_type=JobType.SCORE_LEADS, step="explanation", actor_user_id=actor_user_id)
    explained = 0

    try:
        score_rows = db.scalars(select(LeadScore).where(LeadScore.id.in_(scored_ids))).all()
        leads_by_id = {lead.id: lead for lead in db.scalars(select(Lead).where(Lead.id.in_([score.lead_id for score in score_rows]))).all()}

        for score_row in score_rows:
            lead = leads_by_id.get(score_row.lead_id)
            if not lead:
                continue

            reasons: list[str] = []
            for key, value in score_row.score_breakdown.items():
                reasons.append(f"{key}:{value}")

            prompt = build_score_explanation_prompt(
                company_name=lead.company_name,
                vertical=lead.vertical.value,
                score=score_row.score_total,
                grade=score_row.score_grade,
                reasons=reasons,
            )

            try:
                explanation, recommended_angle, recommended_outreach = _llm_generate_outputs(prompt)
            except Exception:
                explanation, recommended_angle, recommended_outreach = fallback_explanation(
                    company_name=lead.company_name,
                    vertical=lead.vertical.value,
                    score=score_row.score_total,
                    reasons=reasons,
                )

            score_row.llm_explanation = explanation
            score_row.recommended_angle = recommended_angle
            score_row.recommended_outreach = recommended_outreach

            db.add(
                LeadActivity(
                    lead_id=lead.id,
                    user_id=actor_user_id,
                    activity_type=ActivityType.SCORE,
                    message="Score explanation and outreach generated",
                    meta={"prompt_preview": prompt[:300]},
                )
            )
            explained += 1

        db.commit()
        return _finish_job_step(db, job=explanation_job, success=True, details={"explained": explained})
    except Exception as exc:  # pragma: no cover
        db.rollback()
        return _finish_job_step(
            db,
            job=explanation_job,
            success=False,
            details={"explained": explained},
            error_text=str(exc),
        )


def run_daily_digest(db: Session, actor_user_id: uuid.UUID | None) -> JobRun:
    digest_job = _start_job_step(db, job_type=JobType.DAILY_DIGEST, step="daily_digest", actor_user_id=actor_user_id)

    try:
        status_counts = {
            row[0].value: row[1]
            for row in db.execute(select(LeadPipeline.status, func.count()).group_by(LeadPipeline.status)).all()
        }
        total_leads = db.scalar(select(func.count()).select_from(Lead)) or 0

        details = {
            "generated_at": utcnow().isoformat(),
            "total_leads": total_leads,
            "status_counts": status_counts,
        }
        return _finish_job_step(db, job=digest_job, success=True, details=details)
    except Exception as exc:  # pragma: no cover
        db.rollback()
        return _finish_job_step(db, job=digest_job, success=False, details={}, error_text=str(exc))
