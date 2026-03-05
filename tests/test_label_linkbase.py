"""xbrl_core.linkbase.label のテスト。"""

from pathlib import Path

import pytest

from xbrl_core.linkbase.label import RawLabel, parse_label_linkbase
from xbrl_core.errors import XbrlParseError

FIXTURES = Path(__file__).parent / "fixtures" / "taxonomy_mini"


class TestParseLabelLinkbase:
    """parse_label_linkbase のテスト。"""

    def test_parse_ja(self):
        lab_path = (
            FIXTURES / "taxonomy" / "jppfs" / "2025-11-01" / "label"
            / "jppfs_2025-11-01_lab.xml"
        )
        xml = lab_path.read_bytes()
        labels = parse_label_linkbase(xml)
        assert len(labels) > 0
        for lab in labels:
            assert isinstance(lab, RawLabel)
            assert lab.lang == "ja"
            assert lab.text

    def test_parse_en(self):
        lab_path = (
            FIXTURES / "taxonomy" / "jppfs" / "2025-11-01" / "label"
            / "jppfs_2025-11-01_lab-en.xml"
        )
        xml = lab_path.read_bytes()
        labels = parse_label_linkbase(xml)
        assert len(labels) > 0
        for lab in labels:
            assert lab.lang == "en"

    def test_filer_lab(self):
        lab_path = FIXTURES / "filer" / "filer_lab.xml"
        xml = lab_path.read_bytes()
        labels = parse_label_linkbase(xml)
        assert isinstance(labels, tuple)

    def test_filer_lab_en(self):
        lab_path = FIXTURES / "filer" / "filer_lab-en.xml"
        xml = lab_path.read_bytes()
        labels = parse_label_linkbase(xml)
        assert isinstance(labels, tuple)

    def test_malformed_raises(self):
        with pytest.raises(XbrlParseError):
            parse_label_linkbase(b"<not valid xml")


class TestRawLabel:
    """RawLabel のテスト。"""

    def test_fields(self):
        lab = RawLabel(
            concept_href="jppfs_cor_2025-11-01.xsd#jppfs_cor_NetSales",
            concept_name="NetSales",
            text="売上高",
            lang="ja",
            role="http://www.xbrl.org/2003/role/label",
        )
        assert lab.concept_name == "NetSales"
        assert lab.text == "売上高"
        assert lab.lang == "ja"
