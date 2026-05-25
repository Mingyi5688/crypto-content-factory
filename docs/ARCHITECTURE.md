# Architecture

## Goal

Build a high-throughput crypto content pipeline that turns public market signals into original, compliant posts for Binance Square and OKX Orbit.

## Data Flow

```mermaid
flowchart LR
    A["Sources: X, Reddit, YouTube, RSS"] --> B["Raw candidate pool"]
    B --> C["Scoring: recency, engagement, source weight"]
    C --> D["Original draft generator"]
    D --> E["Compliance checks"]
    E --> F["Approved queue"]
    F --> G["Binance Square publisher"]
    F --> H["OKX outbox / future official publisher"]
```

## Source Strategy

- X: use official recent search or filtered stream. Avoid browser automation and rate-limit bypassing.
- Reddit: start with subreddit JSON feeds or official API credentials if available.
- YouTube: use YouTube Data API search first; add transcript extraction only when permitted by the source and use case.
- RSS: use reputable crypto publications for factual anchors.

## Generation Strategy

The MVP generator is template-based to prove the pipeline. The production generator should synthesize multiple independent sources into one original post:

- What happened.
- Why the market cares.
- What to watch next.
- Risk and uncertainty.
- Source links.

## Publishing Strategy

- Binance Square: official OpenAPI where available.
- OKX Orbit: outbox-first until a public posting API is available. If an official API appears, implement it behind the same publisher interface.

## Guardrails

- Keep source URLs with every generated post.
- Do not copy full posts, images, or creator-specific wording.
- Avoid direct investment advice, guaranteed returns, or explicit buy/sell instructions.
- Use configurable daily limits per platform/account.
- Keep dry-run mode as the default for new accounts and new prompts.

