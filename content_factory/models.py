from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_datetime(value: str | None) -> datetime:
    if not value:
        return utc_now()
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return utc_now()
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


@dataclass(slots=True)
class RawItem:
    source: str
    source_item_id: str
    source_url: str
    title: str
    text: str
    author: str = ""
    published_at: datetime = field(default_factory=utc_now)
    metrics: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class Draft:
    raw_item_id: int
    title: str
    body: str
    score: float
    status: str = "draft"
    platform: str = "all"

