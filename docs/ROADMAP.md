# Roadmap

## Phase 1: Local MVP

- SQLite candidate pool.
- File/RSS/Reddit/X/YouTube source adapters.
- Template-based original drafting.
- Basic compliance checks.
- Binance dry-run and OKX outbox.

## Phase 2: Production Content Engine

- Add Postgres.
- Add Redis or queue worker.
- Add n8n scheduling and manual emergency stop.
- Add LLM provider for multi-source synthesis.
- Add similarity checks against source text and prior drafts.
- Add image policy: only generated, licensed, or owned images.

## Phase 3: Publishing Operations

- Binance Square official publishing with daily limits.
- OKX official publishing if API becomes available.
- If OKX remains web-only, keep a human-controlled or explicitly approved browser workflow with conservative limits.
- Add analytics ingestion for views, comments, likes, and payout attribution.

## Phase 4: Scale

- Topic clustering.
- KOL list scoring.
- Multi-language generation.
- Account-level pacing.
- Quality-based publishing allocation instead of raw volume.

