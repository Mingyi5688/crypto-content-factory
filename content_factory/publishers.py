from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path


BINANCE_CONTENT_ADD_URL = "https://www.binance.com/bapi/composite/v1/public/pgc/openApi/content/add"


class BinanceSquarePublisher:
    def __init__(self, dry_run: bool = True, api_key: str | None = None):
        self.dry_run = dry_run
        self.api_key = api_key or os.environ.get("BINANCE_SQUARE_OPENAPI_KEY")

    def publish(self, title: str, body: str) -> dict:
        text = f"{title}\n\n{body}"
        if self.dry_run:
            outbox = Path("outbox/binance")
            outbox.mkdir(parents=True, exist_ok=True)
            path = outbox / f"draft-{abs(hash(text))}.txt"
            path.write_text(text, encoding="utf-8")
            return {"status": "dry_run", "path": str(path)}

        if not self.api_key:
            raise RuntimeError("Missing BINANCE_SQUARE_OPENAPI_KEY")

        payload = json.dumps({"bodyTextOnly": text}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            BINANCE_CONTENT_ADD_URL,
            data=payload,
            method="POST",
            headers={
                "X-Square-OpenAPI-Key": self.api_key,
                "Content-Type": "application/json",
                "clienttype": "binanceSkill",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
        post_id = (result.get("data") or {}).get("id")
        if post_id:
            result["post_url"] = f"https://www.binance.com/square/post/{post_id}"
        return result


class OkxOutboxPublisher:
    """Writes OKX-ready drafts until an official posting API is available."""

    def publish(self, title: str, body: str) -> dict:
        text = f"# {title}\n\n{body}\n"
        outbox = Path("outbox/okx")
        outbox.mkdir(parents=True, exist_ok=True)
        path = outbox / f"draft-{abs(hash(text))}.md"
        path.write_text(text, encoding="utf-8")
        return {"status": "outbox", "path": str(path)}

