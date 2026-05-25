from __future__ import annotations

import re


BLOCKED_PATTERNS = [
    r"保证收益",
    r"稳赚",
    r"必赚",
    r"梭哈",
    r"无风险",
    r"内幕消息",
    r"马上买入",
    r"立刻买入",
    r"开\s*多",
    r"开\s*空",
    r"目标价\s*\d+",
]


def check_draft(title: str, body: str) -> dict:
    text = f"{title}\n{body}"
    flags: list[str] = []
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            flags.append(f"blocked_pattern:{pattern}")

    has_source = "来源：" in body or "Source:" in body
    if not has_source:
        flags.append("missing_source")

    if len(body) < 280:
        flags.append("too_short")

    status = "approved" if not flags else "needs_review"
    return {
        "status": status,
        "flags": flags,
        "disclaimer": "仅供信息和教育用途，不构成投资建议。",
    }

