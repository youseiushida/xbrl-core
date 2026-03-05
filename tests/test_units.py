"""xbrl_core.units のテスト。"""


from xbrl_core.units import (
    SimpleMeasure,
    DivideMeasure,
    StructuredUnit,
    structure_units,
)
from xbrl_core.parser import RawUnit
from xbrl_core._namespaces import NS_ISO4217, NS_XBRLI


def _make_raw_unit_simple(unit_id: str, prefix: str, local_name: str) -> RawUnit:
    """テスト用 SimpleMeasure の RawUnit を構築する。"""
    xml = (
        f'<xbrli:unit id="{unit_id}" '
        f'xmlns:xbrli="http://www.xbrl.org/2003/instance" '
        f'xmlns:iso4217="http://www.xbrl.org/2003/iso4217">'
        f"<xbrli:measure>{prefix}:{local_name}</xbrli:measure>"
        f"</xbrli:unit>"
    )
    return RawUnit(unit_id=unit_id, source_line=1, xml=xml)


def _make_raw_unit_divide(unit_id: str) -> RawUnit:
    """テスト用 DivideMeasure の RawUnit を構築する。"""
    xml = (
        f'<xbrli:unit id="{unit_id}" '
        f'xmlns:xbrli="http://www.xbrl.org/2003/instance" '
        f'xmlns:iso4217="http://www.xbrl.org/2003/iso4217">'
        f"<xbrli:divide>"
        f"<xbrli:unitNumerator><xbrli:measure>iso4217:JPY</xbrli:measure></xbrli:unitNumerator>"
        f"<xbrli:unitDenominator><xbrli:measure>xbrli:shares</xbrli:measure></xbrli:unitDenominator>"
        f"</xbrli:divide>"
        f"</xbrli:unit>"
    )
    return RawUnit(unit_id=unit_id, source_line=1, xml=xml)


class TestStructureUnits:
    """structure_units のテスト。"""

    def test_jpy_unit(self):
        raw = _make_raw_unit_simple("u1", "iso4217", "JPY")
        result = structure_units([raw])
        assert "u1" in result
        unit = result["u1"]
        assert isinstance(unit.measure, SimpleMeasure)
        assert unit.measure.namespace_uri == NS_ISO4217
        assert unit.measure.local_name == "JPY"
        assert unit.is_monetary is True
        assert unit.currency_code == "JPY"

    def test_pure_unit(self):
        raw = _make_raw_unit_simple("u2", "xbrli", "pure")
        result = structure_units([raw])
        unit = result["u2"]
        assert unit.is_pure is True
        assert unit.is_monetary is False

    def test_shares_unit(self):
        raw = _make_raw_unit_simple("u3", "xbrli", "shares")
        result = structure_units([raw])
        unit = result["u3"]
        assert unit.is_shares is True

    def test_divide_unit(self):
        raw = _make_raw_unit_divide("u4")
        result = structure_units([raw])
        unit = result["u4"]
        assert isinstance(unit.measure, DivideMeasure)
        assert unit.is_per_share is True
        assert unit.currency_code == "JPY"

    def test_none_unit_id_skipped(self):
        raw = RawUnit(unit_id=None, source_line=1, xml="<dummy/>")
        result = structure_units([raw])
        assert len(result) == 0


class TestStructuredUnitProperties:
    """StructuredUnit のプロパティテスト。"""

    def test_is_monetary_false_for_pure(self):
        unit = StructuredUnit(
            unit_id="u1",
            measure=SimpleMeasure(namespace_uri=NS_XBRLI, local_name="pure", raw_text="xbrli:pure"),
            source_line=1,
        )
        assert unit.is_monetary is False
        assert unit.is_pure is True

    def test_currency_code_none_for_pure(self):
        unit = StructuredUnit(
            unit_id="u1",
            measure=SimpleMeasure(namespace_uri=NS_XBRLI, local_name="pure", raw_text="xbrli:pure"),
            source_line=1,
        )
        assert unit.currency_code is None
