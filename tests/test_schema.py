"""xbrl_core.schema のテスト。"""

from pathlib import Path

import pytest

from xbrl_core.schema.elements import ElementDefinition, parse_xsd_elements
from xbrl_core.schema.resolver import SchemaResolver
from xbrl_core.errors import XbrlParseError

FIXTURES = Path(__file__).parent / "fixtures" / "taxonomy_mini"


class TestParseXsdElements:
    """parse_xsd_elements のテスト。"""

    _SAMPLE_XSD = b"""<?xml version="1.0" encoding="UTF-8"?>
<xsd:schema xmlns:xsd="http://www.w3.org/2001/XMLSchema"
            xmlns:xbrli="http://www.xbrl.org/2003/instance"
            targetNamespace="http://example.com/test">
  <xsd:element name="NetSales"
               type="xbrli:monetaryItemType"
               substitutionGroup="xbrli:item"
               xbrli:periodType="duration"
               xbrli:balance="credit"
               nillable="true"/>
  <xsd:element name="TotalAssets"
               type="xbrli:monetaryItemType"
               substitutionGroup="xbrli:item"
               xbrli:periodType="instant"
               xbrli:balance="debit"
               nillable="true"/>
  <xsd:element name="AssetsAbstract"
               type="xbrli:stringItemType"
               substitutionGroup="xbrli:item"
               abstract="true"
               nillable="false"/>
</xsd:schema>"""

    def test_parse_elements(self):
        elements = parse_xsd_elements(self._SAMPLE_XSD)
        assert len(elements) == 3
        for name, elem in elements.items():
            assert isinstance(elem, ElementDefinition)
            assert elem.name == name

    def test_period_type(self):
        elements = parse_xsd_elements(self._SAMPLE_XSD)
        assert elements["NetSales"].period_type == "duration"
        assert elements["TotalAssets"].period_type == "instant"

    def test_balance(self):
        elements = parse_xsd_elements(self._SAMPLE_XSD)
        assert elements["NetSales"].balance == "credit"
        assert elements["TotalAssets"].balance == "debit"

    def test_abstract_flag(self):
        elements = parse_xsd_elements(self._SAMPLE_XSD)
        assert elements["AssetsAbstract"].abstract is True
        assert elements["NetSales"].abstract is False

    def test_nillable_flag(self):
        elements = parse_xsd_elements(self._SAMPLE_XSD)
        assert elements["NetSales"].nillable is True
        assert elements["AssetsAbstract"].nillable is False

    def test_fixture_xsd_parses(self):
        xsd_path = FIXTURES / "filer" / "filer.xsd"
        xsd = xsd_path.read_bytes()
        elements = parse_xsd_elements(xsd)
        assert isinstance(elements, dict)

    def test_malformed_raises(self):
        with pytest.raises(XbrlParseError):
            parse_xsd_elements(b"<not valid xml")

    def test_empty_xsd(self):
        xsd = b"""<?xml version="1.0" encoding="UTF-8"?>
<schema xmlns="http://www.w3.org/2001/XMLSchema"
        targetNamespace="http://example.com/test"/>"""
        elements = parse_xsd_elements(xsd)
        assert len(elements) == 0


class TestElementDefinition:
    """ElementDefinition のテスト。"""

    def test_fields(self):
        elem = ElementDefinition(
            name="NetSales",
            namespace_uri="http://example.com/test",
            type_name="xbrli:monetaryItemType",
            period_type="duration",
            balance="credit",
            abstract=False,
            substitution_group="xbrli:item",
            nillable=True,
        )
        assert elem.name == "NetSales"
        assert elem.namespace_uri == "http://example.com/test"
        assert elem.period_type == "duration"
        assert elem.balance == "credit"
        assert elem.abstract is False
        assert elem.nillable is True

    def test_abstract(self):
        elem = ElementDefinition(
            name="AssetsAbstract",
            namespace_uri="http://example.com/test",
            type_name="xbrli:stringItemType",
            period_type=None,
            balance=None,
            abstract=True,
            substitution_group="xbrli:item",
            nillable=False,
        )
        assert elem.abstract is True

    def test_namespace_uri(self):
        elements = parse_xsd_elements(TestParseXsdElements._SAMPLE_XSD)
        for elem in elements.values():
            assert elem.namespace_uri == "http://example.com/test"

    def test_namespace_uri_missing(self):
        xsd = b"""<?xml version="1.0" encoding="UTF-8"?>
<xsd:schema xmlns:xsd="http://www.w3.org/2001/XMLSchema"
            xmlns:xbrli="http://www.xbrl.org/2003/instance">
  <xsd:element name="Foo"
               type="xbrli:monetaryItemType"
               substitutionGroup="xbrli:item"
               xbrli:periodType="duration"
               nillable="true"/>
</xsd:schema>"""
        elements = parse_xsd_elements(xsd)
        assert elements["Foo"].namespace_uri == ""


class TestSchemaResolver:
    """SchemaResolver Protocol のテスト。"""

    def test_protocol(self):
        class _TestResolver:
            def resolve(self, schema_ref: str) -> bytes | None:
                return None

        resolver = _TestResolver()
        assert isinstance(resolver, SchemaResolver)
