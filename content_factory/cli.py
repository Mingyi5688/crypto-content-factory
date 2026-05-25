from __future__ import annotations

import argparse
import json
from pathlib import Path

from .adapters.file_source import load_items
from .adapters.reddit_source import fetch_subreddit
from .adapters.rss_source import fetch_rss
from .adapters.x_source import fetch_recent_posts
from .adapters.youtube_source import search_videos
from .compliance import check_draft
from .db import ContentDb, row_to_raw_item
from .generator import OriginalDraftGenerator
from .publishers import BinanceSquarePublisher, OkxOutboxPublisher
from .scoring import score_item


def main() -> None:
    parser = argparse.ArgumentParser(prog="content_factory")
    parser.add_argument("--db", default="data/content_factory.sqlite3")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init-db")

    file_parser = sub.add_parser("ingest-file")
    file_parser.add_argument("--file", required=True)

    rss_parser = sub.add_parser("ingest-rss")
    rss_parser.add_argument("--url", required=True)

    reddit_parser = sub.add_parser("ingest-reddit")
    reddit_parser.add_argument("--subreddit", required=True)
    reddit_parser.add_argument("--sort", default="hot")
    reddit_parser.add_argument("--limit", type=int, default=50)

    x_parser = sub.add_parser("ingest-x")
    x_parser.add_argument("--query", required=True)
    x_parser.add_argument("--limit", type=int, default=100)

    yt_parser = sub.add_parser("ingest-youtube")
    yt_parser.add_argument("--query", required=True)
    yt_parser.add_argument("--limit", type=int, default=25)

    generate_parser = sub.add_parser("generate")
    generate_parser.add_argument("--limit", type=int, default=20)

    review_parser = sub.add_parser("review")
    review_parser.add_argument("--limit", type=int, default=20)

    publish_parser = sub.add_parser("publish")
    publish_parser.add_argument("--platform", choices=["binance", "okx"], required=True)
    publish_parser.add_argument("--limit", type=int, default=5)
    publish_parser.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()
    db = ContentDb(args.db)

    if args.command == "init-db":
        db.init()
        print(f"initialized {args.db}")
        return

    db.init()

    if args.command == "ingest-file":
        _ingest(db, load_items(args.file))
    elif args.command == "ingest-rss":
        _ingest(db, fetch_rss(args.url))
    elif args.command == "ingest-reddit":
        _ingest(db, fetch_subreddit(args.subreddit, args.sort, args.limit))
    elif args.command == "ingest-x":
        _ingest(db, fetch_recent_posts(args.query, args.limit))
    elif args.command == "ingest-youtube":
        _ingest(db, search_videos(args.query, args.limit))
    elif args.command == "generate":
        _generate(db, args.limit)
    elif args.command == "review":
        _review(db, args.limit)
    elif args.command == "publish":
        _publish(db, args.platform, args.limit, args.dry_run)


def _ingest(db: ContentDb, items) -> None:
    inserted = db.upsert_raw_items(items)
    print(json.dumps({"received": len(items), "inserted": inserted}, ensure_ascii=False))


def _generate(db: ContentDb, limit: int) -> None:
    generator = OriginalDraftGenerator()
    created = 0
    for row in db.get_raw_candidates(limit):
        item = row_to_raw_item(row)
        score = score_item(item)
        db.update_raw_score(int(row["id"]), score)
        draft = generator.create(int(row["id"]), item, score)
        compliance = check_draft(draft.title, draft.body)
        draft.status = compliance["status"]
        db.insert_draft(draft, compliance)
        created += 1
    print(json.dumps({"created": created}, ensure_ascii=False))


def _review(db: ContentDb, limit: int) -> None:
    rows = db.get_drafts(limit)
    for row in rows:
        print(f"[{row['id']}] {row['status']} score={row['score']:.2f} {row['title']}")


def _publish(db: ContentDb, platform: str, limit: int, dry_run: bool) -> None:
    publisher = BinanceSquarePublisher(dry_run=dry_run) if platform == "binance" else OkxOutboxPublisher()
    published = 0
    exported = 0
    for row in db.get_publishable_drafts(limit, platform):
        result = publisher.publish(row["title"], row["body"])
        print(json.dumps({"draft_id": row["id"], "result": result}, ensure_ascii=False))
        if result.get("code") == "000000":
            db.mark_draft_published(int(row["id"]))
            published += 1
        elif result.get("status") in {"dry_run", "outbox"}:
            db.mark_draft_status(int(row["id"]), "exported")
            exported += 1
    print(json.dumps({"published": published, "exported": exported, "platform": platform}, ensure_ascii=False))
