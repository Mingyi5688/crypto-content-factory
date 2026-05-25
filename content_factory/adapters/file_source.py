from __future__ import annotations

import json
from pathlib import Path

from ..models import RawItem, parse_datetime


def load_items(path: str | Path) -> list[RawItem]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    items: list[RawItem] = []
    for row in data:
        items.append(
            RawItem(
                source=row.get("source", "file"),
                source_item_id=str(row["source_item_id"]),
                source_url=row["source_url"],
                author=row.get("author", ""),
                title=row.get("title", ""),
                text=row.get("text", ""),
                published_at=parse_datetime(row.get("published_at")),
                metrics=row.get("metrics", {}),
            )
        )
    return items

