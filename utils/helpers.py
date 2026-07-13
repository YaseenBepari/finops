"""Small, domain-neutral parsing helpers."""

from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation


def clean_text(value: object | None) -> str | None:
    """Return stripped text, treating empty values as missing."""

    if value is None:
        return None
    text = str(value).strip()
    return text or None


def parse_decimal(value: object | None) -> Decimal | None:
    """Parse a common billing numeric value without floating-point loss."""

    text = clean_text(value)
    if text is None:
        return None
    try:
        return Decimal(text.replace(",", "").replace("$", ""))
    except InvalidOperation:
        return None


def parse_datetime(value: object | None) -> datetime | None:
    """Parse ISO-like date/time input and normalize timestamps to UTC."""

    text = clean_text(value)
    if text is None:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = datetime.strptime(text, "%Y/%m/%d")
        except ValueError:
            return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def parse_date(value: object | None) -> date | None:
    """Parse a source date, accepting ISO dates and supported timestamps."""

    text = clean_text(value)
    if text is None:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        parsed = parse_datetime(text)
        return parsed.date() if parsed else None
