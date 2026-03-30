from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Vertical = Literal["roofing", "restaurants"]


@dataclass(frozen=True)
class ScoreInput:
    vertical: Vertical
    employee_count: int | None
    annual_revenue: float | None
    has_website: bool
    has_phone: bool
    has_email: bool
    city: str | None
    email_domain: str | None


@dataclass(frozen=True)
class ScoreBreakdown:
    segment_fit: int
    revenue_fit: int
    contactability: int
    digital_presence: int
    geo_fit: int


@dataclass(frozen=True)
class ScoreResult:
    total: int
    grade: Literal["A", "B", "C", "D"]
    breakdown: ScoreBreakdown
    reasons: list[str]


def _score_segment(vertical: Vertical, employee_count: int | None) -> tuple[int, str]:
    if employee_count is None:
        return 5, "employee count missing"

    if vertical == "roofing":
        if 5 <= employee_count <= 40:
            return 25, "roofing headcount in ideal SMB range"
        if 2 <= employee_count <= 60:
            return 18, "roofing headcount acceptable"
        return 8, "roofing headcount outside target"

    if 10 <= employee_count <= 80:
        return 25, "restaurant headcount in ideal range"
    if 5 <= employee_count <= 120:
        return 18, "restaurant headcount acceptable"
    return 8, "restaurant headcount outside target"


def _score_revenue(vertical: Vertical, annual_revenue: float | None) -> tuple[int, str]:
    if annual_revenue is None:
        return 5, "revenue missing"

    if vertical == "roofing":
        if 700_000 <= annual_revenue <= 18_000_000:
            return 25, "roofing revenue in target band"
        if 400_000 <= annual_revenue <= 25_000_000:
            return 17, "roofing revenue near target"
        return 7, "roofing revenue outside target"

    if 900_000 <= annual_revenue <= 35_000_000:
        return 25, "restaurant revenue in target band"
    if 500_000 <= annual_revenue <= 45_000_000:
        return 17, "restaurant revenue near target"
    return 7, "restaurant revenue outside target"


def _score_contactability(has_phone: bool, has_email: bool, email_domain: str | None) -> tuple[int, str]:
    score = 0
    reasons: list[str] = []

    if has_phone:
        score += 10
        reasons.append("phone available")

    if has_email:
        score += 8
        reasons.append("email available")

    if email_domain and email_domain not in {"gmail.com", "yahoo.com", "outlook.com", "hotmail.com"}:
        score += 7
        reasons.append("business email domain")

    if score == 0:
        return 0, "no direct contact channel"

    return min(score, 25), ", ".join(reasons)


def _score_digital_presence(has_website: bool) -> tuple[int, str]:
    if has_website:
        return 15, "website available"
    return 3, "no website found"


def _score_geo_fit(city: str | None) -> tuple[int, str]:
    if not city:
        return 5, "city missing"

    primary_markets = {
        "new york",
        "chicago",
        "los angeles",
        "dallas",
        "miami",
        "atlanta",
        "phoenix",
        "denver",
        "seattle",
        "boston",
    }
    if city.strip().lower() in primary_markets:
        return 10, "city in primary target market"

    return 6, "city in secondary market"


def _to_grade(total: int) -> Literal["A", "B", "C", "D"]:
    if total >= 85:
        return "A"
    if total >= 70:
        return "B"
    if total >= 55:
        return "C"
    return "D"


def score_lead(data: ScoreInput) -> ScoreResult:
    segment_fit, r1 = _score_segment(data.vertical, data.employee_count)
    revenue_fit, r2 = _score_revenue(data.vertical, data.annual_revenue)
    contactability, r3 = _score_contactability(data.has_phone, data.has_email, data.email_domain)
    digital_presence, r4 = _score_digital_presence(data.has_website)
    geo_fit, r5 = _score_geo_fit(data.city)

    breakdown = ScoreBreakdown(
        segment_fit=segment_fit,
        revenue_fit=revenue_fit,
        contactability=contactability,
        digital_presence=digital_presence,
        geo_fit=geo_fit,
    )
    total = min(100, segment_fit + revenue_fit + contactability + digital_presence + geo_fit)

    return ScoreResult(
        total=total,
        grade=_to_grade(total),
        breakdown=breakdown,
        reasons=[r1, r2, r3, r4, r5],
    )
