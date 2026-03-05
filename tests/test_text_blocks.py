"""xbrl_core.text.blocks のテスト。"""

import pytest

from xbrl_core.text.blocks import TextBlock, extract_text_blocks
from xbrl_core.parser import RawFact
from xbrl_core.contexts import StructuredContext
from xbrl_core.periods import InstantPeriod, DurationPeriod
from xbrl_core.errors import XbrlParseError

import datetime


def _make_context(period_type: str = "instant") -> StructuredContext:
    """テスト用 StructuredContext を作成する。"""
    if period_type == "instant":
        period = InstantPeriod(instant=datetime.date(2026, 3, 31))
    else:
        period = DurationPeriod(
            start_date=datetime.date(2025, 4, 1),
            end_date=datetime.date(2026, 3, 31),
        )
    return StructuredContext(
        context_id="ctx1",
        period=period,
        entity_id="E00001",
        dimensions=(),
        source_line=None,
        entity_scheme="http://example.com",
    )


def _make_fact(
    local_name: str = "BusinessRisksTextBlock",
    value: str | None = "<p>Risk description</p>",
    is_nil: bool = False,
    unit_ref: str | None = None,
    context_ref: str = "ctx1",
) -> RawFact:
    """テスト用 RawFact を作成する。"""
    return RawFact(
        concept_qname=f"{{http://example.com}}{local_name}",
        namespace_uri="http://example.com",
        local_name=local_name,
        context_ref=context_ref,
        unit_ref=unit_ref,
        decimals=None,
        value_raw=value,
        is_nil=is_nil,
        fact_id=None,
        xml_lang="ja",
        source_line=1,
        order=0,
    )


class TestExtractTextBlocks:
    """extract_text_blocks のテスト。"""

    def test_extract_basic(self):
        ctx = _make_context()
        fact = _make_fact()
        blocks = extract_text_blocks([fact], {"ctx1": ctx})
        assert len(blocks) == 1
        assert blocks[0].concept == "BusinessRisksTextBlock"
        assert blocks[0].html == "<p>Risk description</p>"

    def test_non_textblock_skipped(self):
        ctx = _make_context()
        fact = _make_fact(local_name="NetSales")
        blocks = extract_text_blocks([fact], {"ctx1": ctx})
        assert len(blocks) == 0

    def test_nil_skipped(self):
        ctx = _make_context()
        fact = _make_fact(is_nil=True, value=None)
        blocks = extract_text_blocks([fact], {"ctx1": ctx})
        assert len(blocks) == 0

    def test_empty_value_skipped(self):
        ctx = _make_context()
        fact = _make_fact(value="   ")
        blocks = extract_text_blocks([fact], {"ctx1": ctx})
        assert len(blocks) == 0

    def test_with_unit_skipped(self):
        ctx = _make_context()
        fact = _make_fact(unit_ref="JPY")
        blocks = extract_text_blocks([fact], {"ctx1": ctx})
        assert len(blocks) == 0

    def test_missing_context_raises(self):
        fact = _make_fact()
        with pytest.raises(XbrlParseError):
            extract_text_blocks([fact], {})

    def test_custom_suffix(self):
        ctx = _make_context()
        fact = _make_fact(local_name="SomeNoteBlock")
        blocks = extract_text_blocks([fact], {"ctx1": ctx}, suffix="NoteBlock")
        assert len(blocks) == 1

    def test_period_preserved(self):
        ctx = _make_context("duration")
        fact = _make_fact()
        blocks = extract_text_blocks([fact], {"ctx1": ctx})
        assert isinstance(blocks[0].period, DurationPeriod)

    def test_multiple_blocks(self):
        ctx = _make_context()
        facts = [
            _make_fact(local_name="RiskTextBlock"),
            _make_fact(local_name="PolicyTextBlock"),
            _make_fact(local_name="NetSales"),
        ]
        blocks = extract_text_blocks(facts, {"ctx1": ctx})
        assert len(blocks) == 2

    def test_no_is_consolidated_field(self):
        """TextBlock に is_consolidated フィールドがないことを確認。"""
        block = TextBlock(
            concept="TestTextBlock",
            namespace_uri="http://example.com",
            concept_qname="{http://example.com}TestTextBlock",
            html="<p>test</p>",
            context_ref="ctx1",
            period=InstantPeriod(instant=datetime.date(2026, 3, 31)),
        )
        assert not hasattr(block, "is_consolidated")


class TestTextBlock:
    """TextBlock のテスト。"""

    def test_fields(self):
        block = TextBlock(
            concept="RiskTextBlock",
            namespace_uri="http://example.com",
            concept_qname="{http://example.com}RiskTextBlock",
            html="<p>content</p>",
            context_ref="ctx1",
            period=InstantPeriod(instant=datetime.date(2026, 3, 31)),
            fact_id="fact_001",
        )
        assert block.concept == "RiskTextBlock"
        assert block.fact_id == "fact_001"

    def test_frozen(self):
        block = TextBlock(
            concept="TestTextBlock",
            namespace_uri="http://example.com",
            concept_qname="{http://example.com}TestTextBlock",
            html="<p>test</p>",
            context_ref="ctx1",
            period=InstantPeriod(instant=datetime.date(2026, 3, 31)),
        )
        with pytest.raises(AttributeError):
            block.concept = "changed"  # type: ignore[misc]
