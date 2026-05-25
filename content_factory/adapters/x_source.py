from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request

from ..models import RawItem, parse_datetime


X_RECENT_SEARCH_URL = "https://api.x.com/2/tweets/search/recent"


def fetch_recent_posts(query: str, limit: int = 100, bearer_token: str | None = None) -> list[RawItem]:
    token = bearer_token or os.environ.get("X_BEARER_TOKEN")
    if not token:
        raise RuntimeError("Missing X_BEARER_TOKEN")

    params = {
        "query": query,
        "max_results": str(min(max(limit, 10), 100)),
        "tweet.fields": "created_at,public_metrics,author_id",
        "expansions": "author_id",
        "user.fields": "username,name",
    }
    url = f"{X_RECENT_SEARCH_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    users = {
        user["id"]: user.get("username") or user.get("name", "")
        for user in payload.get("includes", {}).get("users", [])
    }
    items: list[RawItem] = []
    for post in payload.get("data", []):
        metrics = post.get("public_metrics", {})
        username = users.get(post.get("author_id", ""), "")
        items.append(
            RawItem(
                source="x",
                source_item_id=post["id"],
                source_url=f"https://x.com/{username}/status/{post['id']}" if username else f"https://x.com/i/web/status/{post['id']}",
                author=username,
                title=post["text"][:90],
                text=post["text"],
                published_at=parse_datetime(post.get("created_at")),
                metrics={
                    "likes": metrics.get("like_count", 0),
                    "comments": metrics.get("reply_count", 0),
                    "shares": metrics.get("retweet_count", 0) + metrics.get("quote_count", 0),
                },
            )
        )
    return items

