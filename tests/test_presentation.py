"""xbrl_core.linkbase.presentation のテスト。"""

from pathlib import Path

import pytest

from xbrl_core.linkbase.presentation import (
    PresentationNode,
    PresentationTree,
    merge_presentation_trees,
    parse_presentation_linkbase,
)
from xbrl_core.errors import XbrlParseError

FIXTURES = Path(__file__).parent / "fixtures" / "linkbase_presentation"


class TestParsePresentation:
    """parse_presentation_linkbase のテスト。"""

    def test_simple_bs(self):
        xml = (FIXTURES / "simple_bs.xml").read_bytes()
        trees = parse_presentation_linkbase(xml)
        assert len(trees) >= 1
        for tree in trees.values():
            assert isinstance(tree, PresentationTree)
            assert tree.node_count > 0

    def test_multi_role(self):
        xml = (FIXTURES / "multi_role.xml").read_bytes()
        trees = parse_presentation_linkbase(xml)
        assert len(trees) >= 2

    def test_empty(self):
        xml = (FIXTURES / "empty.xml").read_bytes()
        trees = parse_presentation_linkbase(xml)
        assert len(trees) == 0

    def test_malformed_raises(self):
        xml = (FIXTURES / "malformed.xml").read_bytes()
        with pytest.raises(XbrlParseError):
            parse_presentation_linkbase(xml)

    def test_cyclic(self):
        xml = (FIXTURES / "cyclic.xml").read_bytes()
        with pytest.warns(match="循環参照"):
            trees = parse_presentation_linkbase(xml)
        # 循環があってもパース自体は成功する
        assert isinstance(trees, dict)

    def test_concept_variants(self):
        xml = (FIXTURES / "concept_variants.xml").read_bytes()
        trees = parse_presentation_linkbase(xml)
        for tree in trees.values():
            nodes = tree.flatten()
            assert len(nodes) > 0


class TestPresentationNode:
    """PresentationNode のプロパティテスト。"""

    def test_is_total(self):
        node = PresentationNode(
            concept="TotalAssets",
            href="test.xsd#TotalAssets",
            order=1.0,
            preferred_label="http://www.xbrl.org/2003/role/totalLabel",
        )
        assert node.is_total is True

    def test_is_not_total(self):
        node = PresentationNode(
            concept="Assets",
            href="test.xsd#Assets",
            order=1.0,
        )
        assert node.is_total is False

    def test_is_abstract(self):
        node = PresentationNode(
            concept="AssetsAbstract",
            href="test.xsd#AssetsAbstract",
            order=1.0,
            is_abstract=True,
        )
        assert node.is_abstract is True

    def test_repr(self):
        node = PresentationNode(
            concept="Cash",
            href="test.xsd#Cash",
            order=1.0,
        )
        assert "Cash" in repr(node)


class TestPresentationTree:
    """PresentationTree のメソッドテスト。"""

    def test_flatten(self):
        child = PresentationNode(
            concept="Cash", href="t.xsd#Cash", order=1.0, depth=1,
        )
        root = PresentationNode(
            concept="AssetsAbstract",
            href="t.xsd#AssetsAbstract",
            order=0.0,
            depth=0,
            children=(child,),
            is_abstract=True,
        )
        tree = PresentationTree(role_uri="http://example.com/role", roots=(root,), node_count=2)
        flat = tree.flatten()
        assert len(flat) == 2

    def test_flatten_skip_abstract(self):
        child = PresentationNode(
            concept="Cash", href="t.xsd#Cash", order=1.0, depth=1,
        )
        root = PresentationNode(
            concept="AssetsAbstract",
            href="t.xsd#AssetsAbstract",
            order=0.0,
            depth=0,
            children=(child,),
            is_abstract=True,
        )
        tree = PresentationTree(role_uri="http://example.com/role", roots=(root,), node_count=2)
        flat = tree.flatten(skip_abstract=True)
        assert len(flat) == 1
        assert flat[0].concept == "Cash"

    def test_line_items_roots(self):
        item = PresentationNode(concept="Cash", href="t.xsd#Cash", order=1.0, depth=2)
        li = PresentationNode(
            concept="BSLineItems",
            href="t.xsd#BSLineItems",
            order=0.0,
            depth=1,
            children=(item,),
        )
        root = PresentationNode(
            concept="BSHeading",
            href="t.xsd#BSHeading",
            order=0.0,
            depth=0,
            children=(li,),
        )
        tree = PresentationTree(role_uri="http://example.com/role", roots=(root,), node_count=3)
        li_roots = tree.line_items_roots()
        assert len(li_roots) == 1
        assert li_roots[0].concept == "Cash"


class TestMergePresentationTrees:
    """merge_presentation_trees のテスト。"""

    def test_merge_empty(self):
        result = merge_presentation_trees()
        assert result == {}

    def test_merge_single(self):
        tree = PresentationTree(role_uri="http://example.com/role", roots=(), node_count=0)
        result = merge_presentation_trees({"role": tree})
        assert "role" in result

    def test_merge_disjoint_roles(self):
        t1 = {"role1": PresentationTree(role_uri="role1", roots=(), node_count=0)}
        t2 = {"role2": PresentationTree(role_uri="role2", roots=(), node_count=0)}
        result = merge_presentation_trees(t1, t2)
        assert "role1" in result
        assert "role2" in result
