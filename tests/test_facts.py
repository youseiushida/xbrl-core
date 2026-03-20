"""xbrl_core.facts のテスト。"""

import datetime
from collections.abc import Sequence
from decimal import Decimal

import pytest

from xbrl_core.facts import build_line_items
from xbrl_core.parser import RawFact, parse_xbrl_facts
from xbrl_core.contexts import StructuredContext, structure_contexts
from xbrl_core.periods import InstantPeriod
from xbrl_core.models.financial import LabelInfo, LabelSource
from xbrl_core._linkbase_utils import ROLE_LABEL
from xbrl_core.errors import XbrlParseError


def _make_raw_fact(**overrides) -> RawFact:
    defaults = dict(
        concept_qname="{http://example.com}Revenue",
        namespace_uri="http://example.com",
        local_name="Revenue",
        context_ref="ctx1",
        unit_ref="u1",
        decimals=0,
        value_raw="1000000",
        is_nil=False,
        fact_id=None,
        xml_lang=None,
        source_line=10,
        order=0,
        value_inner_xml=None,
    )
    defaults.update(overrides)
    return RawFact(**defaults)


def _make_context_map() -> dict[str, StructuredContext]:
    return {
        "ctx1": StructuredContext(
            context_id="ctx1",
            period=InstantPeriod(datetime.date(2025, 3, 31)),
            entity_id="E00001",
            dimensions=(),
            source_line=1,
        ),
    }


class _TestResolver:
    def resolve(self, concept_qname: str, lang: str, role: str = ROLE_LABEL) -> LabelInfo | None:
        name = concept_qname.split("}")[-1] if "}" in concept_qname else concept_qname
        return LabelInfo(text=name, role=role, lang=lang, source=LabelSource.STANDARD)

    def resolve_batch(self, concept_qnames: Sequence[str], lang: str, role: str = ROLE_LABEL) -> dict[str, LabelInfo | None]:
        return {qn: self.resolve(qn, lang, role) for qn in concept_qnames}


class TestBuildLineItems:
    """build_line_items のテスト。"""

    def test_basic_conversion(self):
        fact = _make_raw_fact()
        ctx_map = _make_context_map()
        items = build_line_items([fact], ctx_map)
        assert len(items) == 1
        item = items[0]
        assert item.local_name == "Revenue"
        assert item.value == Decimal("1000000")
        assert item.context_id == "ctx1"

    def test_nil_fact(self):
        fact = _make_raw_fact(is_nil=True, value_raw=None)
        ctx_map = _make_context_map()
        items = build_line_items([fact], ctx_map)
        assert items[0].value is None

    def test_text_fact(self):
        fact = _make_raw_fact(unit_ref=None, decimals=None, value_raw="Test Corp")
        ctx_map = _make_context_map()
        items = build_line_items([fact], ctx_map)
        assert items[0].value == "Test Corp"

    def test_text_fact_value_raw_none_returns_empty(self):
        """iXBRL 空要素で value_raw=None の場合、空文字を返す (GH bug report)。"""
        fact = _make_raw_fact(unit_ref=None, decimals=None, value_raw=None)
        ctx_map = _make_context_map()
        items = build_line_items([fact], ctx_map)
        assert items[0].value == ""

    def test_missing_context_raises(self):
        fact = _make_raw_fact(context_ref="missing")
        ctx_map = _make_context_map()
        with pytest.raises(XbrlParseError):
            build_line_items([fact], ctx_map)

    def test_without_resolver_uses_fallback(self):
        fact = _make_raw_fact()
        ctx_map = _make_context_map()
        items = build_line_items([fact], ctx_map, resolver=None)
        assert len(items[0].labels) == 1
        assert items[0].labels[0].source == LabelSource.FALLBACK
        assert items[0].labels[0].text == "Revenue"

    def test_with_resolver(self):
        fact = _make_raw_fact()
        ctx_map = _make_context_map()
        resolver = _TestResolver()
        items = build_line_items([fact], ctx_map, resolver=resolver, langs=("ja", "en"))
        assert len(items[0].labels) == 2
        assert items[0].labels[0].lang == "ja"
        assert items[0].labels[1].lang == "en"

    def test_preserves_order(self):
        facts = [
            _make_raw_fact(order=0, local_name="A", concept_qname="{http://example.com}A"),
            _make_raw_fact(order=1, local_name="B", concept_qname="{http://example.com}B"),
        ]
        ctx_map = _make_context_map()
        items = build_line_items(facts, ctx_map)
        assert items[0].local_name == "A"
        assert items[1].local_name == "B"


class TestBuildLineItemsIntegration:
    """parse_xbrl_facts → structure_contexts → build_line_items の統合テスト。"""

    def test_end_to_end(self):
        xbrl = b"""<?xml version="1.0" encoding="UTF-8"?>
<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance"
            xmlns:link="http://www.xbrl.org/2003/linkbase"
            xmlns:xlink="http://www.w3.org/1999/xlink"
            xmlns:iso4217="http://www.xbrl.org/2003/iso4217"
            xmlns:test="http://example.com/test">
  <link:schemaRef xlink:type="simple" xlink:href="test.xsd"/>
  <xbrli:context id="ctx1">
    <xbrli:entity><xbrli:identifier scheme="http://example.com">E00001</xbrli:identifier></xbrli:entity>
    <xbrli:period><xbrli:instant>2025-03-31</xbrli:instant></xbrli:period>
  </xbrli:context>
  <xbrli:unit id="u1"><xbrli:measure>iso4217:JPY</xbrli:measure></xbrli:unit>
  <test:Revenue contextRef="ctx1" unitRef="u1" decimals="0">500000</test:Revenue>
  <test:Expenses contextRef="ctx1" unitRef="u1" decimals="0">300000</test:Expenses>
</xbrli:xbrl>"""
        parsed = parse_xbrl_facts(xbrl)
        ctx_map = structure_contexts(parsed.contexts)
        items = build_line_items(parsed.facts, ctx_map)
        assert len(items) == 2
        assert items[0].value == Decimal("500000")
        assert items[1].value == Decimal("300000")
        assert items[0].period == InstantPeriod(datetime.date(2025, 3, 31))
