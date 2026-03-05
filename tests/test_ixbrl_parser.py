"""xbrl_core.ixbrl_parser のテスト。"""

from pathlib import Path

import pytest

from xbrl_core.ixbrl_parser import parse_ixbrl_facts, merge_ixbrl_results
from xbrl_core.ixbrl.format_registry import FormatRegistry
from xbrl_core.parser import ParsedXBRL
from xbrl_core.errors import XbrlParseError, XbrlWarning

FIXTURES = Path(__file__).parent / "fixtures" / "ixbrl"


class TestParseIxbrlFacts:
    """parse_ixbrl_facts のテスト。"""

    def test_simple_numeric(self):
        data = (FIXTURES / "simple_numeric.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        assert isinstance(result, ParsedXBRL)
        assert result.source_format == "inline"
        assert len(result.facts) == 2
        assert len(result.contexts) == 1
        assert len(result.units) == 1

    def test_numeric_values(self):
        data = (FIXTURES / "simple_numeric.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        facts_by_name = {f.local_name: f for f in result.facts}

        # 8,225 × 10^6 = 8225000000
        net_sales = facts_by_name["NetSales"]
        assert net_sales.value_raw == "8225000000"
        assert net_sales.decimals == -6

        # 500000 × 10^0 = 500000
        cash = facts_by_name["CashAndDeposits"]
        assert cash.value_raw == "500000"

    def test_simple_text(self):
        data = (FIXTURES / "simple_text.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        assert len(result.facts) >= 3
        facts_by_name = {f.local_name: f for f in result.facts}

        assert facts_by_name["DocumentName"].value_raw == "決算短信"
        assert facts_by_name["EDINETCodeDEI"].value_raw == "E05070"

    def test_boolean_format(self):
        data = (FIXTURES / "simple_text.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        facts_by_name = {f.local_name: f for f in result.facts}

        assert facts_by_name["BooleanTrue"].value_raw == "true"
        assert facts_by_name["BooleanFalse"].value_raw == "false"

    def test_cjk_date_without_registry(self):
        """CJK 日付フォーマットは registry に登録しないとパススルーされる。"""
        data = (FIXTURES / "simple_text.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        facts_by_name = {f.local_name: f for f in result.facts}
        # デフォルトレジストリには dateyearmonthdaycjk がないのでそのまま返る
        assert facts_by_name["FilingDate"].value_raw == "2026年3月4日"

    def test_cjk_date_with_custom_registry(self):
        """CJK 日付フォーマットを registry に登録すると変換される。"""
        import re
        pattern = re.compile(r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日")

        def cjk_date(text: str) -> str:
            m = pattern.search(text)
            if m is None:
                raise ValueError(f"CJK date parse failed: {text!r}")
            return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"

        reg = FormatRegistry()
        reg.register("dateyearmonthdaycjk", cjk_date)

        data = (FIXTURES / "simple_text.htm").read_bytes()
        result = parse_ixbrl_facts(data, format_registry=reg)
        facts_by_name = {f.local_name: f for f in result.facts}
        assert facts_by_name["FilingDate"].value_raw == "2026-03-04"

    def test_hidden_facts(self):
        data = (FIXTURES / "hidden_facts.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        # hidden 内の Fact + body 内の Fact
        assert len(result.facts) >= 2

    def test_nil_facts(self):
        data = (FIXTURES / "nil_facts.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        assert len(result.facts) >= 1
        for fact in result.facts:
            assert fact.is_nil is True
            assert fact.value_raw is None

    def test_empty_document(self):
        data = (FIXTURES / "empty.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        assert len(result.facts) == 0
        assert len(result.contexts) >= 1

    def test_malformed_raises(self):
        data = (FIXTURES / "malformed.htm").read_bytes()
        with pytest.raises(XbrlParseError):
            parse_ixbrl_facts(data)

    def test_continuation_simple(self):
        """continuedAt で分割されたテキストが連結される。"""
        data = (FIXTURES / "continuation.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        facts_by_name = {f.local_name: f for f in result.facts}

        assert facts_by_name["SimpleText"].value_raw == "Part1Part2"

    def test_continuation_chain(self):
        """continuation のチェーン（3要素）が全て連結される。"""
        data = (FIXTURES / "continuation.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        facts_by_name = {f.local_name: f for f in result.facts}

        assert facts_by_name["ChainText"].value_raw == "AlphaBetaGamma"

    def test_continuation_plain_unaffected(self):
        """continuedAt のない nonNumeric は影響を受けない。"""
        data = (FIXTURES / "continuation.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        facts_by_name = {f.local_name: f for f in result.facts}

        assert facts_by_name["PlainText"].value_raw == "NoContinuation"

    def test_continuation_with_html(self):
        """continuation 内に HTML 子要素がある場合 inner_xml が連結される。"""
        data = (FIXTURES / "continuation.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        facts_by_name = {f.local_name: f for f in result.facts}

        fact = facts_by_name["HtmlText"]
        assert "bold" in fact.value_raw
        assert "italic" in fact.value_raw
        assert fact.value_inner_xml is not None
        assert "<b>" in fact.value_inner_xml or "<b" in fact.value_inner_xml

    def test_continuation_circular_warns(self):
        """循環参照の continuation は警告を出し、循環前までのテキストを返す。"""
        data = (FIXTURES / "continuation_circular.htm").read_bytes()
        with pytest.warns(XbrlWarning, match="circular"):
            result = parse_ixbrl_facts(data)
        facts_by_name = {f.local_name: f for f in result.facts}
        # Start + Middle + End まで取得し、循環で停止
        assert "Start" in facts_by_name["CircularText"].value_raw
        assert "Middle" in facts_by_name["CircularText"].value_raw
        assert "End" in facts_by_name["CircularText"].value_raw

    def test_schema_refs(self):
        data = (FIXTURES / "simple_numeric.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        assert len(result.schema_refs) >= 1
        assert result.schema_refs[0].href == "test.xsd"

    def test_context_ids(self):
        data = (FIXTURES / "simple_numeric.htm").read_bytes()
        result = parse_ixbrl_facts(data)
        ctx_ids = {c.context_id for c in result.contexts}
        assert "CurrentYearDuration" in ctx_ids

    def test_not_html_raises(self):
        xml = b"""<?xml version="1.0"?><root/>"""
        with pytest.raises(XbrlParseError):
            parse_ixbrl_facts(xml)

    def test_html_without_ix_ns_raises(self):
        xml = b"""<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml"><head/><body/></html>"""
        with pytest.raises(XbrlParseError):
            parse_ixbrl_facts(xml)

    def test_bom_stripped(self):
        data = (FIXTURES / "simple_numeric.htm").read_bytes()
        bom_data = b"\xef\xbb\xbf" + data
        result = parse_ixbrl_facts(bom_data)
        assert len(result.facts) == 2


class TestMergeIxbrlResults:
    """merge_ixbrl_results のテスト。"""

    def test_merge_two(self):
        data = (FIXTURES / "simple_numeric.htm").read_bytes()
        r1 = parse_ixbrl_facts(data, source_path="file1.htm")
        r2 = parse_ixbrl_facts(data, source_path="file2.htm")
        merged = merge_ixbrl_results([r1, r2])
        assert merged.source_path == "(merged)"
        assert merged.source_format == "inline"
        # Facts are doubled
        assert len(merged.facts) == 4
        # But contexts/units are deduplicated
        assert len(merged.contexts) == 1
        assert len(merged.units) == 1

    def test_merge_empty(self):
        merged = merge_ixbrl_results([])
        assert len(merged.facts) == 0

    def test_order_renumbered(self):
        data = (FIXTURES / "simple_numeric.htm").read_bytes()
        r1 = parse_ixbrl_facts(data)
        r2 = parse_ixbrl_facts(data)
        merged = merge_ixbrl_results([r1, r2])
        orders = [f.order for f in merged.facts]
        assert orders == [0, 1, 2, 3]
