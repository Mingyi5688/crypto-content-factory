from __future__ import annotations

import json
import urllib.parse
import urllib.request

from ..models import RawItem, parse_datetime


def fetch_subreddit(subreddit: str, sort: str = "hot", limit: int = 50) -> list[RawItem]:
    safe_subreddit = urllib.parse.quote(subreddit.strip().lstrip("r/"))
    safe_sort = sort if sort in {"hot", "new", "top", "rising"} else "hot"
    url = f"https://www.reddit.com/r/{safe_subreddit}/{safe_sort}.json?limit={min(max(limit, 1), 100)}"
    req = urllib.request.Request(url, headers={"User-Agent": "crypto-content-factory/0.1"})
    with urllib.request.urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    items: list[RawItem] = []
    for child in payload.get("data", {}).get("children", []):
        data = child.get("data", {})
        item_id = data.get("id", "")
        permalink = data.get("permalink", "")
        if not item_id:
            continue
        title = data.get("title", "")
        text = data.get("selftext", "") or data.get("url", "")
        items.append(
            RawItem(
                source="reddit",
                source_item_id=item_id,
                source_url=f"https://www.reddit.com{permalink}" if permalink else data.get("url", ""),
                author=data.get("author", ""),
                title=title,
                text=text,
                published_at=parse_datetime(None),
                metrics={
                    "likes": data.get("ups", 0),
                    "comments": data.get("num_comments", 0),
                },
            )
        )
    return items

