"""xbrl_core.linkbase.calculation のテスト。"""

from pathlib import Path

import pytest

from xbrl_core.linkbase.calculation import (
    CalculationArc,
    CalculationLinkbase,
    CalculationTree,
    parse_calculation_linkbase,
)
from xbrl_core.errors import XbrlParseError

FIXTURES = Path(__file__).parent / "fixtures" / "linkbase_calculation"


class TestParseCalculation:
    """parse_calculation_linkbase のテスト。"""

    def test_standard_pl(self):
        xml = (FIXTURES / "standard_pl.xml").read_bytes()
        lb = parse_calculation_linkbase(xml)
        assert isinstance(lb, CalculationLinkbase)
        assert len(lb.role_uris) >= 1
        for tree in lb.trees.values():
            assert isinstance(tree, CalculationTree)
            assert len(tree.arcs) > 0

    def test_standard_bs(self):
        xml = (FIXTURES / "standard_bs.xml").read_bytes()
        lb = parse_calculation_linkbase(xml)
        assert len(lb.trees) >= 1

    def test_filer_pl(self):
        xml = (FIXTURES / "filer_pl.xml").read_bytes()
        lb = parse_calculation_linkbase(xml)
        assert isinstance(lb, CalculationLinkbase)

    def test_empty(self):
        xml = (FIXTURES / "empty.xml").read_bytes()
        lb = parse_calculation_linkbase(xml)
        assert len(lb.trees) == 0

    def test_malformed_raises(self):
        xml = (FIXTURES / "malformed.xml").read_bytes()
        with pytest.raises(XbrlParseError):
            parse_calculation_linkbase(xml)


class TestCalculationLinkbaseApi:
    """CalculationLinkbase の API テスト。"""

    def test_children_of(self):
        xml = (FIXTURES / "standard_pl.xml").read_bytes()
        lb = parse_calculation_linkbase(xml)
        # roots から始めて子を探す
        for tree in lb.trees.values():
            for root_concept in tree.roots:
                children = lb.children_of(root_concept, role_uri=tree.role_uri)
                assert isinstance(children, tuple)

    def test_parent_of(self):
        xml = (FIXTURES / "standard_pl.xml").read_bytes()
        lb = parse_calculation_linkbase(xml)
        for tree in lb.trees.values():
            for arc in tree.arcs:
                parents = lb.parent_of(arc.child, role_uri=tree.role_uri)
                assert len(parents) >= 1

    def test_children_of_cross_role(self):
        xml = (FIXTURES / "standard_pl.xml").read_bytes()
        lb = parse_calculation_linkbase(xml)
        for tree in lb.trees.values():
            for root_concept in tree.roots:
                children = lb.children_of(root_concept)
                assert isinstance(children, tuple)

    def test_ancestors_of(self):
        xml = (FIXTURES / "standard_pl.xml").read_bytes()
        lb = parse_calculation_linkbase(xml)
        for tree in lb.trees.values():
            if tree.arcs:
                child_concept = tree.arcs[0].child
                ancestors = lb.ancestors_of(child_concept, role_uri=tree.role_uri)
                assert isinstance(ancestors, tuple)


class TestCalculationArc:
    """CalculationArc のテスト。"""

    def test_repr_plus(self):
        arc = CalculationArc(
            parent="GrossProfit",
            child="NetSales",
            parent_href="t.xsd#GrossProfit",
            child_href="t.xsd#NetSales",
            weight=1,
            order=1.0,
            role_uri="http://example.com/role",
        )
        assert "+" in repr(arc)

    def test_repr_minus(self):
        arc = CalculationArc(
            parent="GrossProfit",
            child="CostOfSales",
            parent_href="t.xsd#GrossProfit",
            child_href="t.xsd#CostOfSales",
            weight=-1,
            order=2.0,
            role_uri="http://example.com/role",
        )
        assert "-" in repr(arc)
