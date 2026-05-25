from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Iterable

from .models import Draft, RawItem, parse_datetime, utc_now


DEFAULT_DB_PATH = Path("data/content_factory.sqlite3")


class ContentDb:
    def __init__(self, path: str | Path = DEFAULT_DB_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def init(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS raw_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    source_item_id TEXT NOT NULL,
                    source_url TEXT NOT NULL,
                    author TEXT NOT NULL DEFAULT '',
                    title TEXT NOT NULL,
                    text TEXT NOT NULL,
                    published_at TEXT NOT NULL,
                    metrics_json TEXT NOT NULL DEFAULT '{}',
                    score REAL NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    UNIQUE(source, source_item_id)
                );

                CREATE TABLE IF NOT EXISTS drafts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    raw_item_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    body TEXT NOT NULL,
                    score REAL NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'draft',
                    platform TEXT NOT NULL DEFAULT 'all',
                    compliance_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    published_at TEXT,
                    FOREIGN KEY(raw_item_id) REFERENCES raw_items(id)
                );

                CREATE TABLE IF NOT EXISTS publish_jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    draft_id INTEGER NOT NULL,
                    platform TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    response_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(draft_id) REFERENCES drafts(id)
                );
                """
            )

    def upsert_raw_items(self, items: Iterable[RawItem]) -> int:
        inserted = 0
        now = utc_now().isoformat()
        with self.connect() as conn:
            for item in items:
                before = conn.total_changes
                conn.execute(
                    """
                    INSERT OR IGNORE INTO raw_items (
                        source, source_item_id, source_url, author, title, text,
                        published_at, metrics_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item.source,
                        item.source_item_id,
                        item.source_url,
                        item.author,
                        item.title.strip(),
                        item.text.strip(),
                        item.published_at.isoformat(),
                        json.dumps(item.metrics, ensure_ascii=False),
                        now,
                    ),
                )
                if conn.total_changes > before:
                    inserted += 1
        return inserted

    def get_raw_candidates(self, limit: int) -> list[sqlite3.Row]:
        with self.connect() as conn:
            return list(
                conn.execute(
                    """
                    SELECT ri.*
                    FROM raw_items ri
                    LEFT JOIN drafts d ON d.raw_item_id = ri.id
                    WHERE d.id IS NULL
                    ORDER BY ri.published_at DESC
                    LIMIT ?
                    """,
                    (limit,),
                )
            )

    def update_raw_score(self, raw_item_id: int, score: float) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE raw_items SET score = ? WHERE id = ?", (score, raw_item_id))

    def insert_draft(self, draft: Draft, compliance: dict) -> int:
        now = utc_now().isoformat()
        with self.connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO drafts (
                    raw_item_id, title, body, score, status, platform,
                    compliance_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    draft.raw_item_id,
                    draft.title,
                    draft.body,
                    draft.score,
                    draft.status,
                    draft.platform,
                    json.dumps(compliance, ensure_ascii=False),
                    now,
                ),
            )
            return int(cursor.lastrowid)

    def get_publishable_drafts(self, limit: int, platform: str | None = None) -> list[sqlite3.Row]:
        query = "SELECT * FROM drafts WHERE status = 'approved'"
        params: list[object] = []
        if platform:
            query += " AND platform IN ('all', ?)"
            params.append(platform)
        query += " ORDER BY score DESC, created_at ASC LIMIT ?"
        params.append(limit)
        with self.connect() as conn:
            return list(conn.execute(query, params))

    def get_drafts(self, limit: int = 20) -> list[sqlite3.Row]:
        with self.connect() as conn:
            return list(conn.execute("SELECT * FROM drafts ORDER BY created_at DESC LIMIT ?", (limit,)))

    def mark_draft_status(self, draft_id: int, status: str) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE drafts SET status = ? WHERE id = ?", (status, draft_id))

    def mark_draft_published(self, draft_id: int) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE drafts SET status = 'published', published_at = ? WHERE id = ?",
                (utc_now().isoformat(), draft_id),
            )


def row_to_raw_item(row: sqlite3.Row) -> RawItem:
    return RawItem(
        source=row["source"],
        source_item_id=row["source_item_id"],
        source_url=row["source_url"],
        author=row["author"],
        title=row["title"],
        text=row["text"],
        published_at=parse_datetime(row["published_at"]),
        metrics=json.loads(row["metrics_json"] or "{}"),
    )

