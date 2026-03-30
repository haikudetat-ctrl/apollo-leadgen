from __future__ import annotations


def build_score_explanation_prompt(
    *,
    company_name: str,
    vertical: str,
    score: int,
    grade: str,
    reasons: list[str],
) -> str:
    return (
        "You are a sales analyst. Explain a deterministic lead score and propose a first outreach angle. "
        "Return JSON with keys explanation, recommended_angle, recommended_outreach.\n"
        "The recommended_outreach must be under 100 words, owner-to-owner tone, no fluff, and specific to the lead vertical.\n"
        f"Company: {company_name}\n"
        f"Vertical: {vertical}\n"
        f"Score: {score}\n"
        f"Grade: {grade}\n"
        f"Scoring reasons: {', '.join(reasons)}"
    )


def fallback_explanation(*, company_name: str, vertical: str, score: int, reasons: list[str]) -> tuple[str, str, str]:
    explanation = (
        f"{company_name} scored {score}/100 based on deterministic fit and contactability rules. "
        f"Top factors: {', '.join(reasons[:3])}."
    )
    angle = "Lead with a concise ROI-focused intro, then tailor by vertical pain points and contact channel strength."
    outreach = (
        f"Hi, I'm reaching out because we work with {vertical} owners to tighten lead follow-up and win rate. "
        f"Based on {company_name}'s profile, I can share a practical 30-day plan with low lift. "
        "Open to a quick owner-to-owner call this week?"
    )
    return explanation, angle, " ".join(outreach.split())
