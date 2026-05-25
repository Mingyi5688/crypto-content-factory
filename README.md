# Crypto Content Factory MVP

High-throughput crypto signal collection and original-content drafting for Binance Square and OKX Orbit.

This starter kit intentionally optimizes for:

- Collecting many signals from X, Reddit, YouTube, and RSS.
- Creating original market-education drafts from multiple inputs.
- Keeping citations and source URLs.
- Running compliance checks before publishing.
- Publishing through official APIs where available, with dry-run as the default.

It intentionally does not implement bulk copying, rewritten plagiarism, rate-limit bypassing, or platform-rule evasion.

## Quick Start

```powershell
python -m content_factory init-db
python -m content_factory ingest-file --file examples/sample_items.json
python -m content_factory generate --limit 20
python -m content_factory review
python -m content_factory publish --platform binance --dry-run
```

The default database is `data/content_factory.sqlite3`.

## Real Sources

Copy `config/sources.example.json` to `config/sources.local.json`, then set the relevant environment variables:

```powershell
$env:X_BEARER_TOKEN="..."
$env:YOUTUBE_API_KEY="..."
$env:BINANCE_SQUARE_OPENAPI_KEY="..."
```

Example ingestion commands:

```powershell
python -m content_factory ingest-rss --url "https://www.coindesk.com/arc/outboundfeeds/rss/"
python -m content_factory ingest-reddit --subreddit CryptoCurrency --sort hot --limit 50
python -m content_factory ingest-x --query "(bitcoin OR ethereum OR solana) lang:en -is:retweet -is:reply" --limit 100
python -m content_factory ingest-youtube --query "crypto market analysis" --limit 25
```

## Project Layout

- `content_factory/` - Python package and CLI.
- `config/` - Source and runtime configuration examples.
- `docs/` - Architecture and rollout notes.
- `examples/` - Local sample data.
- `outbox/` - Generated publish payloads and OKX-ready drafts.

## Deployment Direction

For a server version, run the CLI from cron/systemd first. Once the pipeline is stable, move scheduling to n8n and storage to Postgres.

