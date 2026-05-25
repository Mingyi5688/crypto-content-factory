from __future__ import annotations

import re

from .models import Draft, RawItem


TOKEN_RE = re.compile(r"\b(BTC|ETH|SOL|BNB|XRP|DOGE|ETF|DeFi|DEX|L2|AI)\b", re.IGNORECASE)


class OriginalDraftGenerator:
    """Creates an original Chinese analysis draft from a source signal.

    This is deliberately a synthesis template, not a paraphraser. A later LLM
    provider can replace this class while keeping the same compliance contract.
    """

    def create(self, raw_item_id: int, item: RawItem, score: float) -> Draft:
        tokens = sorted({match.group(0).upper() for match in TOKEN_RE.finditer(f"{item.title} {item.text}")})
        topic = "、".join(tokens[:3]) if tokens else "加密市场"
        title = self._title(topic, item.title)
        body = self._body(topic, item)
        return Draft(raw_item_id=raw_item_id, title=title, body=body, score=score)

    def _title(self, topic: str, source_title: str) -> str:
        cleaned = re.sub(r"\s+", " ", source_title).strip()
        if len(cleaned) > 42:
            cleaned = cleaned[:42].rstrip() + "..."
        return f"{topic}观察：{cleaned}"

    def _body(self, topic: str, item: RawItem) -> str:
        signal = self._compress(item.text or item.title, 220)
        return "\n".join(
            [
                f"今天值得跟踪的一个 {topic} 信号，来自 {item.source} 上的公开讨论。",
                "",
                "事件概览：",
                f"{signal}",
                "",
                "为什么重要：",
                "这类信息本身不等于行情结论，但它能反映市场正在关注哪些叙事、资金流向或链上活动。对创作者来说，重点不是追逐单条消息，而是观察它是否被多个独立来源反复提及，以及是否能和价格、成交量、链上数据形成交叉验证。",
                "",
                "接下来可以观察：",
                "1. 相关关键词在 X、Reddit、YouTube 和新闻源中的讨论增速。",
                "2. 交易量、波动率、资金费率或链上活跃地址是否同步变化。",
                "3. 讨论是否从单一 KOL 扩散到更广泛社区。",
                "",
                "风险提醒：",
                "加密市场信息传播很快，热门话题也可能快速反转。本文仅用于信息整理和教育讨论，不构成投资建议，也不代表任何买卖推荐。",
                "",
                f"来源：{item.source_url}",
            ]
        )

    def _compress(self, text: str, max_len: int) -> str:
        cleaned = re.sub(r"\s+", " ", text).strip()
        if len(cleaned) <= max_len:
            return cleaned
        return cleaned[:max_len].rstrip() + "..."

