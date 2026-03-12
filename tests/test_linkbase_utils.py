"""xbrl_core._linkbase_utils のテスト。"""


from xbrl_core._linkbase_utils import (
    ROLE_LABEL,
    ROLE_TOTAL_LABEL,
    ROLE_VERBOSE_LABEL,
    ROLE_TERSE_LABEL,
    ROLE_PERIOD_START_LABEL,
    ROLE_PERIOD_END_LABEL,
    ROLE_NEGATED_LABEL,
    extract_concept_from_href,
    build_namespace_map,
    build_namespace_map_from_elements,
    resolve_href_namespace,
)
from xbrl_core.schema.elements import ElementDefinition


class TestRoleConstants:
    """ラベルロール URI 定数のテスト。"""

    def test_role_label(self):
        assert ROLE_LABEL == "http://www.xbrl.org/2003/role/label"

    def test_role_total_label(self):
        assert ROLE_TOTAL_LABEL == "http://www.xbrl.org/2003/role/totalLabel"

    def test_all_roles_are_strings(self):
        for role in [ROLE_LABEL, ROLE_TOTAL_LABEL, ROLE_VERBOSE_LABEL,
                     ROLE_TERSE_LABEL, ROLE_PERIOD_START_LABEL,
                     ROLE_PERIOD_END_LABEL, ROLE_NEGATED_LABEL]:
            assert isinstance(role, str)
            assert role.startswith("http://www.xbrl.org/2003/role/")


class TestExtractConceptFromHref:
    """extract_concept_from_href のテスト。"""

    def test_standard_taxonomy_href(self):
        href = "../jppfs_cor_2025-11-01.xsd#jppfs_cor_NetSales"
        assert extract_concept_from_href(href) == "NetSales"

    def test_standard_taxonomy_deep_path(self):
        href = "../../taxonomy/jppfs/2025-11-01/jppfs_cor_2025-11-01.xsd#jppfs_cor_TotalAssets"
        assert extract_concept_from_href(href) == "TotalAssets"

    def test_no_fragment(self):
        href = "some_file.xsd"
        assert extract_concept_from_href(href) is None

    def test_empty_fragment(self):
        href = "some_file.xsd#"
        assert extract_concept_from_href(href) is None

    def test_non_standard_xsd_returns_fragment(self):
        """Strategy 1 にマッチしない場合はフラグメント全体を返す。"""
        href = "custom.xsd#SomeConceptName"
        assert extract_concept_from_href(href) == "SomeConceptName"

    def test_filer_taxonomy_returns_fragment(self):
        """提出者タクソノミは Strategy 2 なしなのでフラグメント全体を返す。"""
        href = "jpcrp030000-asr-001_E02144.xsd#jpcrp030000-asr_E02144-000_CustomExpense"
        result = extract_concept_from_href(href)
        # Strategy 2 (backward scan) is not in xbrl_core, so full fragment is returned
        assert result == "jpcrp030000-asr_E02144-000_CustomExpense"


class TestBuildNamespaceMap:
    """build_namespace_map のテスト。"""

    def test_basic(self):
        sources = {
            "jppfs_cor_2025-11-01.xsd": b"""\
<?xml version="1.0" encoding="UTF-8"?>
<xsd:schema xmlns:xsd="http://www.w3.org/2001/XMLSchema"
            targetNamespace="http://disclosure.edinet-fsa.go.jp/taxonomy/jppfs/2025-11-01/jppfs_cor">
</xsd:schema>""",
        }
        ns_map = build_namespace_map(sources)
        assert ns_map == {
            "jppfs_cor_2025-11-01.xsd": "http://disclosure.edinet-fsa.go.jp/taxonomy/jppfs/2025-11-01/jppfs_cor",
        }

    def test_no_target_namespace(self):
        sources = {
            "no_ns.xsd": b"""\
<?xml version="1.0" encoding="UTF-8"?>
<xsd:schema xmlns:xsd="http://www.w3.org/2001/XMLSchema">
</xsd:schema>""",
        }
        ns_map = build_namespace_map(sources)
        assert ns_map == {}

    def test_malformed_xml(self):
        sources = {"bad.xsd": b"<not valid xml"}
        ns_map = build_namespace_map(sources)
        assert ns_map == {}


class TestBuildNamespaceMapFromElements:
    """build_namespace_map_from_elements のテスト。"""

    def test_basic(self):
        elem = ElementDefinition(
            name="NetSales",
            namespace_uri="http://example.com/ns",
            type_name="xbrli:monetaryItemType",
            period_type="duration",
            balance="credit",
            abstract=False,
            substitution_group="xbrli:item",
            nillable=True,
        )
        schemas = {"test.xsd": {"NetSales": elem}}
        ns_map = build_namespace_map_from_elements(schemas)
        assert ns_map == {"test.xsd": "http://example.com/ns"}

    def test_empty_schema_skipped(self):
        schemas: dict[str, dict[str, ElementDefinition]] = {"empty.xsd": {}}
        ns_map = build_namespace_map_from_elements(schemas)
        assert ns_map == {}


class TestResolveHrefNamespace:
    """resolve_href_namespace のテスト。"""

    def test_standard_taxonomy(self):
        ns_map = {
            "jppfs_cor_2025-11-01.xsd": "http://disclosure.edinet-fsa.go.jp/taxonomy/jppfs/2025-11-01/jppfs_cor",
        }
        href = "../jppfs_cor_2025-11-01.xsd#jppfs_cor_NetSales"
        result = resolve_href_namespace(href, ns_map)
        assert result == (
            "http://disclosure.edinet-fsa.go.jp/taxonomy/jppfs/2025-11-01/jppfs_cor",
            "NetSales",
        )

    def test_no_fragment(self):
        ns_map = {"test.xsd": "http://example.com/ns"}
        assert resolve_href_namespace("test.xsd", ns_map) is None

    def test_unknown_xsd(self):
        ns_map = {"known.xsd": "http://example.com/ns"}
        assert resolve_href_namespace("unknown.xsd#Foo", ns_map) is None

    def test_empty_fragment(self):
        ns_map = {"test.xsd": "http://example.com/ns"}
        assert resolve_href_namespace("test.xsd#", ns_map) is None
