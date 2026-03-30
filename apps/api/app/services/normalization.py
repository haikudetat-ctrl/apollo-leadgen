from __future__ import annotations

import re
from urllib.parse import urlparse


def normalize_email(email: str | None) -> str | None:
    if not email:
        return None
    return email.strip().lower()


def normalize_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    digits = re.sub(r"\D", "", phone)
    if not digits:
        return None
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    return digits


def normalize_domain(website: str | None, email: str | None) -> str | None:
    if website:
        parsed = urlparse(website if website.startswith("http") else f"https://{website}")
        host = parsed.netloc.lower().strip()
        if host.startswith("www."):
            host = host[4:]
        if host:
            return host

    normalized_email = normalize_email(email)
    if normalized_email and "@" in normalized_email:
        return normalized_email.split("@", maxsplit=1)[1]

    return None


def normalize_pain_signal_tag(tag: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "_", str(tag).strip().lower()).strip("_")
    return normalized


def normalize_pain_signal_tags(tags: list[str] | None) -> list[str]:
    if not tags:
        return []

    deduped: list[str] = []
    seen: set[str] = set()
    for tag in tags:
        if not tag:
            continue
        normalized = normalize_pain_signal_tag(tag)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        deduped.append(normalized)
    return deduped


def derive_pain_signal_tags(
    *,
    has_website: bool,
    has_phone: bool,
    has_email: bool,
    vertical: str,
    employee_count: int | None,
) -> list[str]:
    tags: list[str] = []

    if not has_website:
        tags.append("no_website")
    if not has_phone:
        tags.append("missing_phone")
    if not has_email:
        tags.append("missing_email")

    if vertical == "roofing" and employee_count is not None and employee_count < 8:
        tags.append("small_field_team")
    if vertical == "restaurants" and employee_count is not None and employee_count > 90:
        tags.append("high_ops_complexity")

    return normalize_pain_signal_tags(tags)
