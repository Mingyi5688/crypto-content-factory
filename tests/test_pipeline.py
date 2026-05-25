from content_factory.compliance import check_draft
from content_factory.generator import OriginalDraftGenerator
from content_factory.models import RawItem


def test_compliance_blocks_investment_promises():
    result = check_draft("BTC 机会", "保证收益，马上买入。来源：https://example.com")
    assert result["status"] == "needs_review"


def test_generator_keeps_source_url():
    item = RawItem(
        source="sample",
        source_item_id="1",
        source_url="https://example.com/source",
        title="Bitcoin ETF inflows rise",
        text="ETF flows are increasing while volatility cools.",
    )
    draft = OriginalDraftGenerator().create(1, item, 1.0)
    assert "来源：https://example.com/source" in draft.body
