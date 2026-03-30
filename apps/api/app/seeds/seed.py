from __future__ import annotations

from datetime import datetime, timezone
from random import Random

from sqlalchemy import select

from prompts import fallback_explanation
from scoring import ScoreInput, score_lead

from app.db.session import SessionLocal
from app.models.enums import ActivityType, JobRunStatus, JobType, PipelineStatus, Vertical
from app.models.job_run import JobRun
from app.models.lead import Lead
from app.models.lead_activity import LeadActivity
from app.models.lead_pipeline import LeadPipeline
from app.models.lead_score import LeadScore
from app.models.user import User
from app.services.normalization import derive_pain_signal_tags, normalize_domain, normalize_pain_signal_tags, normalize_phone
from app.services.pipeline import compute_stale_at


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _seed_users() -> list[dict]:
    return [
        {"email": "owner@leadgen.internal", "full_name": "Taylor Owner"},
        {"email": "analyst@leadgen.internal", "full_name": "Jordan Analyst"},
    ]


def _seed_leads() -> list[dict]:
    return [
        {
            "apollo_id": "ap_roof_110",
            "vertical": Vertical.ROOFING,
            "company_name": "Northside Roof Works",
            "contact_name": "Elliot Park",
            "email": "elliot@northsideroof.com",
            "phone": "(617) 555-0144",
            "website": "https://northsideroof.com",
            "city": "Boston",
            "state": "MA",
            "country": "US",
            "employee_count": 18,
            "annual_revenue": 2_900_000,
        },
        {
            "apollo_id": "ap_roof_111",
            "vertical": Vertical.ROOFING,
            "company_name": "Summit Shield Roofing",
            "contact_name": "Avery Long",
            "email": "avery@gmail.com",
            "phone": "(303) 555-0191",
            "website": "",
            "city": "Denver",
            "state": "CO",
            "country": "US",
            "employee_count": 7,
            "annual_revenue": 930_000,
        },
        {
            "apollo_id": "ap_roof_112",
            "vertical": Vertical.ROOFING,
            "company_name": "Metro Gutter & Roof",
            "contact_name": "Chris Bell",
            "email": "chris@metrogutterroof.com",
            "phone": "(404) 555-0104",
            "website": "https://metrogutterroof.com",
            "city": "Atlanta",
            "state": "GA",
            "country": "US",
            "employee_count": 42,
            "annual_revenue": 7_200_000,
        },
        {
            "apollo_id": "ap_roof_113",
            "vertical": Vertical.ROOFING,
            "company_name": "Pacific Crest Roofing",
            "contact_name": "Nina Brooks",
            "email": "nina@pacificcrestroofing.net",
            "phone": "",
            "website": "https://pacificcrestroofing.net",
            "city": "Seattle",
            "state": "WA",
            "country": "US",
            "employee_count": 28,
            "annual_revenue": 5_500_000,
        },
        {
            "apollo_id": "ap_rest_210",
            "vertical": Vertical.RESTAURANTS,
            "company_name": "Luma Table Group",
            "contact_name": "Sofia Reed",
            "email": "sofia@lumatablegroup.com",
            "phone": "(212) 555-0148",
            "website": "https://lumatablegroup.com",
            "city": "New York",
            "state": "NY",
            "country": "US",
            "employee_count": 65,
            "annual_revenue": 18_400_000,
        },
        {
            "apollo_id": "ap_rest_211",
            "vertical": Vertical.RESTAURANTS,
            "company_name": "Oak Room Kitchens",
            "contact_name": "Luca James",
            "email": "luca@oakroomkitchens.co",
            "phone": "(469) 555-0123",
            "website": "https://oakroomkitchens.co",
            "city": "Dallas",
            "state": "TX",
            "country": "US",
            "employee_count": 22,
            "annual_revenue": 4_300_000,
        },
        {
            "apollo_id": "ap_rest_212",
            "vertical": Vertical.RESTAURANTS,
            "company_name": "Blue Harbor Hospitality",
            "contact_name": "Grace Patel",
            "email": "grace@blueharborhospitality.com",
            "phone": "(305) 555-0105",
            "website": "https://blueharborhospitality.com",
            "city": "Miami",
            "state": "FL",
            "country": "US",
            "employee_count": 98,
            "annual_revenue": 27_000_000,
        },
        {
            "apollo_id": "ap_rest_213",
            "vertical": Vertical.RESTAURANTS,
            "company_name": "Elm Street Eatery",
            "contact_name": "Noah Quinn",
            "email": "noah@elmstreeteatery.com",
            "phone": "",
            "website": "",
            "city": "Phoenix",
            "state": "AZ",
            "country": "US",
            "employee_count": 11,
            "annual_revenue": 1_300_000,
        },
    ]


def seed() -> None:
    random = Random(42)
    statuses = list(PipelineStatus)

    with SessionLocal() as db:
        existing_users = {u.email: u for u in db.scalars(select(User)).all()}
        for payload in _seed_users():
            if payload["email"] not in existing_users:
                user = User(email=payload["email"], full_name=payload["full_name"], is_active=True)
                db.add(user)
        db.commit()

        users = {u.email: u for u in db.scalars(select(User)).all()}
        owner = users["owner@leadgen.internal"]
        analyst = users["analyst@leadgen.internal"]

        for idx, payload in enumerate(_seed_leads()):
            lead = db.scalar(select(Lead).where(Lead.apollo_id == payload["apollo_id"]))
            if lead:
                continue

            lead = Lead(
                apollo_id=payload["apollo_id"],
                vertical=payload["vertical"],
                company_name=payload["company_name"],
                contact_name=payload["contact_name"],
                email=payload["email"],
                phone=payload["phone"],
                website=payload["website"],
                city=payload["city"],
                state=payload["state"],
                country=payload["country"],
                normalized_domain=normalize_domain(payload["website"], payload["email"]),
                normalized_phone=normalize_phone(payload["phone"]),
                employee_count=payload["employee_count"],
                annual_revenue=payload["annual_revenue"],
                pain_signal_tags=normalize_pain_signal_tags(
                    derive_pain_signal_tags(
                        has_website=bool(payload["website"]),
                        has_phone=bool(normalize_phone(payload["phone"])),
                        has_email=bool(payload["email"]),
                        vertical=payload["vertical"].value,
                        employee_count=payload["employee_count"],
                    )
                ),
                owner_user_id=owner.id if idx % 2 == 0 else analyst.id,
                raw_payload=payload,
            )
            db.add(lead)
            db.flush()

            status_value = statuses[idx % len(statuses)]
            db.add(
                LeadPipeline(
                    lead_id=lead.id,
                    status=status_value,
                    status_reason="Seeded status",
                    stale_at=compute_stale_at(status_value),
                    updated_by_user_id=owner.id,
                )
            )

            score = score_lead(
                ScoreInput(
                    vertical=lead.vertical.value,
                    employee_count=lead.employee_count,
                    annual_revenue=lead.annual_revenue,
                    has_website=bool(lead.website),
                    has_phone=bool(lead.phone),
                    has_email=bool(lead.email),
                    city=lead.city,
                    email_domain=lead.normalized_domain,
                )
            )
            explanation, angle, outreach = fallback_explanation(
                company_name=lead.company_name,
                vertical=lead.vertical.value,
                score=score.total,
                reasons=score.reasons,
            )

            db.add(
                LeadScore(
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
                    llm_explanation=explanation,
                    recommended_angle=angle,
                    recommended_outreach=outreach,
                )
            )

            db.add(
                LeadActivity(
                    lead_id=lead.id,
                    user_id=owner.id,
                    activity_type=ActivityType.IMPORT,
                    message="Seeded lead import",
                    meta={"source": "seed-script"},
                )
            )
            db.add(
                LeadActivity(
                    lead_id=lead.id,
                    user_id=analyst.id,
                    activity_type=ActivityType.NOTE,
                    message=f"Follow-up priority {random.choice(['high', 'medium', 'low'])}",
                    meta={"seeded": True},
                )
            )

        db.add(
            JobRun(
                job_type=JobType.APOLLO_IMPORT,
                step="apollo_import",
                status=JobRunStatus.SUCCESS,
                triggered_by_user_id=owner.id,
                started_at=utcnow(),
                ended_at=utcnow(),
                details={"imported": 8, "updated": 0, "duplicates": 0, "source": "seed-script"},
            )
        )

        db.commit()


if __name__ == "__main__":
    seed()
    print("Seed complete")
