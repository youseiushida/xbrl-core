"""xbrl_core.linkbase.definition のテスト。"""

from pathlib import Path


from xbrl_core.linkbase.definition import (
    DefinitionTree,
    HypercubeInfo,
    MemberNode,
    parse_definition_linkbase,
)

FIXTURES = Path(__file__).parent / "fixtures" / "linkbase_definition"


class TestParseDefinition:
    """parse_definition_linkbase のテスト。"""

    def test_simple_bs(self):
        xml = (FIXTURES / "simple_bs.xml").read_bytes()
        trees = parse_definition_linkbase(xml)
        assert len(trees) >= 1
        for tree in trees.values():
            assert isinstance(tree, DefinitionTree)
            assert len(tree.arcs) > 0

    def test_simple_ss(self):
        xml = (FIXTURES / "simple_ss.xml").read_bytes()
        trees = parse_definition_linkbase(xml)
        assert len(trees) >= 1
        # SS にはハイパーキューブがある
        for tree in trees.values():
            if tree.has_hypercube:
                for hc in tree.hypercubes:
                    assert isinstance(hc, HypercubeInfo)
                    assert len(hc.axes) > 0

    def test_multi_role(self):
        xml = (FIXTURES / "multi_role.xml").read_bytes()
        trees = parse_definition_linkbase(xml)
        assert len(trees) >= 2

    def test_general_special(self):
        xml = (FIXTURES / "general_special.xml").read_bytes()
        trees = parse_definition_linkbase(xml)
        # general-special のみの role ではハイパーキューブなし
        for tree in trees.values():
            assert isinstance(tree, DefinitionTree)


class TestDefinitionTree:
    """DefinitionTree のプロパティテスト。"""

    def test_has_hypercube_false(self):
        tree = DefinitionTree(
            role_uri="http://example.com/role",
            arcs=(),
            hypercubes=(),
        )
        assert tree.has_hypercube is False

    def test_repr(self):
        tree = DefinitionTree(
            role_uri="http://example.com/role",
            arcs=(),
            hypercubes=(),
        )
        assert "DefinitionTree" in repr(tree)


class TestMemberNode:
    """MemberNode のテスト。"""

    def test_repr(self):
        node = MemberNode(
            concept="TestMember",
            href="t.xsd#TestMember",
            usable=True,
            children=(),
        )
        assert "TestMember" in repr(node)

    def test_children(self):
        child = MemberNode(concept="Child", href="t.xsd#Child", usable=True)
        parent = MemberNode(
            concept="Parent",
            href="t.xsd#Parent",
            usable=True,
            children=(child,),
        )
        assert len(parent.children) == 1
        assert parent.children[0].concept == "Child"
