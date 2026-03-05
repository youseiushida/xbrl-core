"""xbrl_core.parser のテスト。"""

from pathlib import Path

import pytest

from xbrl_core.parser import parse_xbrl_facts, ParsedXBRL
from xbrl_core.errors import XbrlParseError

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "xbrl_fragments"


class TestParseXbrlFacts:
    """parse_xbrl_facts のテスト。"""

    def test_simple_pl(self):
        xbrl_bytes = (FIXTURES_DIR / "simple_pl.xbrl").read_bytes()
        result = parse_xbrl_facts(xbrl_bytes, source_path="simple_pl.xbrl", strict=False)
        assert isinstance(result, ParsedXBRL)
        assert result.source_format == "instance"
        assert result.fact_count > 0

    def test_invalid_xml_raises(self):
        xbrl_bytes = (FIXTURES_DIR / "invalid_xml.xbrl").read_bytes()
        with pytest.raises(XbrlParseError) as exc_info:
            parse_xbrl_facts(xbrl_bytes)
        assert exc_info.value.code == "XBRL_PARSE_001"

    def test_non_xbrl_root_raises(self):
        xbrl_bytes = (FIXTURES_DIR / "non_xbrl_root.xbrl").read_bytes()
        with pytest.raises(XbrlParseError) as exc_info:
            parse_xbrl_facts(xbrl_bytes)
        assert exc_info.value.code == "XBRL_PARSE_002"

    def test_facts_have_required_fields(self):
        xbrl_bytes = (FIXTURES_DIR / "simple_pl.xbrl").read_bytes()
        result = parse_xbrl_facts(xbrl_bytes, strict=False)
        for fact in result.facts:
            assert fact.concept_qname.startswith("{")
            assert fact.namespace_uri != ""
            assert fact.local_name != ""
            assert fact.context_ref != ""

    def test_contexts_extracted(self):
        xbrl_bytes = (FIXTURES_DIR / "simple_pl.xbrl").read_bytes()
        result = parse_xbrl_facts(xbrl_bytes, strict=False)
        assert len(result.contexts) > 0
        for ctx in result.contexts:
            assert ctx.context_id is not None

    def test_units_extracted(self):
        xbrl_bytes = (FIXTURES_DIR / "simple_pl.xbrl").read_bytes()
        result = parse_xbrl_facts(xbrl_bytes, strict=False)
        assert len(result.units) > 0

    def test_source_path_preserved(self):
        xbrl_bytes = (FIXTURES_DIR / "simple_pl.xbrl").read_bytes()
        result = parse_xbrl_facts(xbrl_bytes, source_path="myfile.xbrl", strict=False)
        assert result.source_path == "myfile.xbrl"


class TestParseXbrlFactsMinimalXbrl:
    """最小限の XBRL で parse_xbrl_facts をテスト。"""

    def test_minimal_with_one_fact(self):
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
  <test:Revenue contextRef="ctx1" unitRef="u1" decimals="0">1000000</test:Revenue>
</xbrli:xbrl>"""
        result = parse_xbrl_facts(xbrl)
        assert result.fact_count == 1
        fact = result.facts[0]
        assert fact.local_name == "Revenue"
        assert fact.value_raw == "1000000"
        assert fact.context_ref == "ctx1"
        assert fact.unit_ref == "u1"
        assert fact.decimals == 0
        assert fact.is_nil is False

    def test_nil_fact(self):
        xbrl = b"""<?xml version="1.0" encoding="UTF-8"?>
<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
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
  <test:Revenue contextRef="ctx1" unitRef="u1" decimals="0" xsi:nil="true"/>
</xbrli:xbrl>"""
        result = parse_xbrl_facts(xbrl)
        assert result.fact_count == 1
        assert result.facts[0].is_nil is True
        assert result.facts[0].value_raw is None

    def test_text_fact(self):
        xbrl = b"""<?xml version="1.0" encoding="UTF-8"?>
<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance"
            xmlns:link="http://www.xbrl.org/2003/linkbase"
            xmlns:xlink="http://www.w3.org/1999/xlink"
            xmlns:test="http://example.com/test"
            xml:lang="ja">
  <link:schemaRef xlink:type="simple" xlink:href="test.xsd"/>
  <xbrli:context id="ctx1">
    <xbrli:entity><xbrli:identifier scheme="http://example.com">E00001</xbrli:identifier></xbrli:entity>
    <xbrli:period><xbrli:instant>2025-03-31</xbrli:instant></xbrli:period>
  </xbrli:context>
  <test:CompanyName contextRef="ctx1">Test Corp</test:CompanyName>
</xbrli:xbrl>"""
        result = parse_xbrl_facts(xbrl)
        assert result.fact_count == 1
        fact = result.facts[0]
        assert fact.local_name == "CompanyName"
        assert fact.value_raw == "Test Corp"
        assert fact.unit_ref is None
        assert fact.xml_lang == "ja"
