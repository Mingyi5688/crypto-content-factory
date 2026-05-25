from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request

from ..models import RawItem, parse_datetime


YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"


def search_videos(query: str, limit: int = 25, api_key: str | None = None) -> list[RawItem]:
    key = api_key or os.environ.get("YOUTUBE_API_KEY")
    if not key:
        raise RuntimeError("Missing YOUTUBE_API_KEY")

    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "order": "date",
        "maxResults": str(min(max(limit, 1), 50)),
        "key": key,
    }
    url = f"{YOUTUBE_SEARCH_URL}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    items: list[RawItem] = []
    for row in payload.get("items", []):
        video_id = row.get("id", {}).get("videoId", "")
        snippet = row.get("snippet", {})
        if not video_id:
            continue
        items.append(
            RawItem(
                source="youtube",
                source_item_id=video_id,
                source_url=f"https://www.youtube.com/watch?v={video_id}",
                author=snippet.get("channelTitle", ""),
                title=snippet.get("title", ""),
                text=snippet.get("description", ""),
                published_at=parse_datetime(snippet.get("publishedAt")),
                metrics={},
            )
        )
    return items

