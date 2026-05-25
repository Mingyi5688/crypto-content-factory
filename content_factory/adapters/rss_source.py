from __future__ import annotations

import hashlib
import urllib.request
import xml.etree.ElementTree as ET

from ..models import RawItem, parse_datetime


def fetch_rss(url: str, timeout: int = 20) -> list[RawItem]:
    req = urllib.request.Request(url, headers={"User-Agent": "crypto-content-factory/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        payload = response.read()

    root = ET.fromstring(payload)
    channel_items = root.findall(".//item")
    items: list[RawItem] = []
    for node in channel_items:
        title = _text(node, "title")
        link = _text(node, "link")
        description = _text(node, "description")
        published = _text(node, "pubDate")
        item_id = _text(node, "guid") or hashlib.sha256(link.encode("utf-8")).hexdigest()
        items.append(
            RawItem(
                source="rss",
                source_item_id=item_id,
                source_url=link,
                title=title,
                text=description,
                published_at=parse_datetime(published),
            )
        )
    return items


def _text(node: ET.Element, tag: str) -> str:
    child = node.find(tag)
    return (child.text or "").strip() if child is not None else ""

