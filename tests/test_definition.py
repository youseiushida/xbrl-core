"""xbrl_core.linkbase.definition のテスト。"""

from pathlib import Path


from xbrl_core.linkbase.definition import (
    ARCROLE_ALL,
    ARCROLE_HYPERCUBE_DIMENSION,
    ARCROLE_DIMENSION_DOMAIN,
    ARCROLE_DIMENSION_DEFAULT,
    ARCROLE_DOMAIN_MEMBER,
    DefinitionArc,
    DefinitionTree,
    DefinitionLinkbase,
    HypercubeInfo,
    MemberNode,
    parse_definition_linkbase,
)

FIXTURES = Path(__file__).parent / "fixtures" / "linkbase_definition"


class TestArcroleConstants:
    """arcrole 定数のテスト。"""

    def test_arcrole_all(self):
        assert ARCROLE_ALL == "http://xbrl.org/int/dim/arcrole/all"

    def test_arcrole_hypercube_dimension(self):
        assert ARCROLE_HYPERCUBE_DIMENSION == "http://xbrl.org/int/dim/arcrole/hypercube-dimension"

    def test_arcrole_dimension_domain(self):
        assert ARCROLE_DIMENSION_DOMAIN == "http://xbrl.org/int/dim/arcrole/dimension-domain"

    def test_arcrole_dimension_default(self):
        assert ARCROLE_DIMENSION_DEFAULT == "http://xbrl.org/int/dim/arcrole/dimension-default"

    def test_arcrole_domain_member(self):
        assert ARCROLE_DOMAIN_MEMBER == "http://xbrl.org/int/dim/arcrole/domain-member"

    def test_importable_from_package(self):
        from xbrl_core import (
            ARCROLE_ALL as a1,
            ARCROLE_HYPERCUBE_DIMENSION as a2,
            ARCROLE_DIMENSION_DOMAIN as a3,
            ARCROLE_DIMENSION_DEFAULT as a4,
            ARCROLE_DOMAIN_MEMBER as a5,
            ARCROLE_SUMMATION as a6,
        )
        assert all(isinstance(a, str) for a in [a1, a2, a3, a4, a5, a6])


class TestParseDefinition:
    """parse_definition_linkbase のテスト。"""

    def test_simple_bs(self):
        xml = (FIXTURES / "simple_bs.xml").read_bytes()
        lb = parse_definition_linkbase(xml)
        assert len(lb.trees) >= 1
        for tree in lb.trees.values():
            assert isinstance(tree, DefinitionTree)
            assert len(tree.arcs) > 0

    def test_simple_ss(self):
        xml = (FIXTURES / "simple_ss.xml").read_bytes()
        lb = parse_definition_linkbase(xml)
        assert len(lb.trees) >= 1
        # SS にはハイパーキューブがある
        for tree in lb.trees.values():
            if tree.has_hypercube:
                for hc in tree.hypercubes:
                    assert isinstance(hc, HypercubeInfo)
                    assert len(hc.axes) > 0

    def test_multi_role(self):
        xml = (FIXTURES / "multi_role.xml").read_bytes()
        lb = parse_definition_linkbase(xml)
        assert len(lb.trees) >= 2

    def test_general_special(self):
        xml = (FIXTURES / "general_special.xml").read_bytes()
        lb = parse_definition_linkbase(xml)
        # general-special のみの role ではハイパーキューブなし
        for tree in lb.trees.values():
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


class TestDefinitionLinkbaseApi:
    """DefinitionLinkbase API のテスト。"""

    @staticmethod
    def _make_linkbase() -> DefinitionLinkbase:
        """テスト用の DefinitionLinkbase を構築する。"""
        arc1 = DefinitionArc(
            from_concept="Heading",
            to_concept="Table",
            from_href="t.xsd#Heading",
            to_href="t.xsd#Table",
            arcrole=ARCROLE_ALL,
            order=1.0,
            closed=False,
            context_element="segment",
        )
        arc2 = DefinitionArc(
            from_concept="Table",
            to_concept="Axis",
            from_href="t.xsd#Table",
            to_href="t.xsd#Axis",
            arcrole=ARCROLE_HYPERCUBE_DIMENSION,
            order=1.0,
        )
        arc3 = DefinitionArc(
            from_concept="Axis",
            to_concept="Domain",
            from_href="t.xsd#Axis",
            to_href="t.xsd#Domain",
            arcrole=ARCROLE_DIMENSION_DOMAIN,
            order=1.0,
        )
        arc4 = DefinitionArc(
            from_concept="Domain",
            to_concept="Member1",
            from_href="t.xsd#Domain",
            to_href="t.xsd#Member1",
            arcrole=ARCROLE_DOMAIN_MEMBER,
            order=1.0,
        )
        role1 = "http://example.com/role/BS"
        tree1 = DefinitionTree(
            role_uri=role1,
            arcs=(arc1, arc2, arc3, arc4),
            hypercubes=(),
        )

        arc5 = DefinitionArc(
            from_concept="Heading2",
            to_concept="Table2",
            from_href="t.xsd#Heading2",
            to_href="t.xsd#Table2",
            arcrole=ARCROLE_ALL,
            order=1.0,
        )
        role2 = "http://example.com/role/PL"
        tree2 = DefinitionTree(
            role_uri=role2,
            arcs=(arc5,),
            hypercubes=(),
        )

        return DefinitionLinkbase(source_path=None, trees={role1: tree1, role2: tree2})

    def test_role_uris(self):
        lb = self._make_linkbase()
        assert len(lb.role_uris) == 2
        assert "http://example.com/role/BS" in lb.role_uris
        assert "http://example.com/role/PL" in lb.role_uris

    def test_get_tree(self):
        lb = self._make_linkbase()
        tree = lb.get_tree("http://example.com/role/BS")
        assert tree is not None
        assert tree.role_uri == "http://example.com/role/BS"
        assert lb.get_tree("http://example.com/role/UNKNOWN") is None

    def test_children_of(self):
        lb = self._make_linkbase()
        children = lb.children_of("Heading", role_uri="http://example.com/role/BS")
        assert len(children) == 1
        assert children[0].to_concept == "Table"

    def test_children_of_cross_role(self):
        lb = self._make_linkbase()
        # Heading exists only in BS, Heading2 only in PL
        all_children = lb.children_of("Heading")
        assert len(all_children) == 1

    def test_parent_of(self):
        lb = self._make_linkbase()
        parents = lb.parent_of("Table", role_uri="http://example.com/role/BS")
        assert len(parents) == 1
        assert parents[0].from_concept == "Heading"

    def test_children_of_arcrole_filter(self):
        lb = self._make_linkbase()
        # Table has children with arcrole hypercube-dimension
        hd = lb.children_of("Table", role_uri="http://example.com/role/BS", arcrole=ARCROLE_HYPERCUBE_DIMENSION)
        assert len(hd) == 1
        assert hd[0].to_concept == "Axis"
        # No children with arcrole domain-member for Table
        dm = lb.children_of("Table", role_uri="http://example.com/role/BS", arcrole=ARCROLE_DOMAIN_MEMBER)
        assert len(dm) == 0

    def test_parent_of_arcrole_filter(self):
        lb = self._make_linkbase()
        parents = lb.parent_of("Member1", arcrole=ARCROLE_DOMAIN_MEMBER)
        assert len(parents) == 1
        assert parents[0].from_concept == "Domain"

    def test_repr(self):
        lb = self._make_linkbase()
        assert "DefinitionLinkbase" in repr(lb)

    def test_from_fixture(self):
        xml = (FIXTURES / "simple_ss.xml").read_bytes()
        lb = parse_definition_linkbase(xml)
        assert isinstance(lb, DefinitionLinkbase)
        assert len(lb.role_uris) >= 1
