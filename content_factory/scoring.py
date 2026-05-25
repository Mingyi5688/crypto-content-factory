from __future__ import annotations

import math
from datetime import timezone

from .models import RawItem, utc_now


SOURCE_WEIGHT = {
    "x": 1.2,
    "reddit": 1.0,
    "youtube": 1.05,
    "rss": 0.95,
    "sample": 1.0,
}


def score_item(item: RawItem) -> float:
    metrics = item.metrics or {}
    engagement = (
        float(metrics.get("likes", 0))
        + 2.0 * float(metrics.get("comments", 0))
        + 3.0 * float(metrics.get("shares", 0))
        + 0.01 * float(metrics.get("views", 0))
    )
    engagement_score = math.log1p(max(engagement, 0))
    age_hours = max(
        (utc_now() - item.published_at.astimezone(timezone.utc)).total_seconds() / 3600,
        0,
    )
    recency_score = max(0.2, 1.0 / (1.0 + age_hours / 18.0))
    source_weight = SOURCE_WEIGHT.get(item.source, 1.0)
    text_bonus = 1.0 if len(item.text) > 180 else 0.75
    return round(engagement_score * recency_score * source_weight * text_bonus, 4)

