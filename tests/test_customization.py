"""concept_extractor / warning_class / error_class カスタマイズのテスト。

各パーサーの公開 API に追加された 3 つのパラメータが正しく伝播することを検証する。
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from xbrl_core.errors import XbrlParseError

# ---------------------------------------------------------------------------
# カスタムクラス（edinet 側を模擬）
# ---------------------------------------------------------------------------


class CustomWarning(UserWarning):
    """テスト用カスタム警告。"""


class CustomParseError(XbrlParseError):
    """テスト用カスタムエラー。"""


def custom_concept_extractor(href: str) -> str | None:
    """_[A-Z] 後方スキャンで concept ローカル名を抽出する（Strategy 2 模擬）。"""
    if "#" not in href:
        return None
    fragment = href.rsplit("#", 1)[1]
    if not fragment:
        return None
    # 末尾から _[A-Z] を逆走査
    m = re.search(r"_([A-Z][A-Za-z0-9]*)$", fragment)
    if m:
        return m.group(1)
    return fragment


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

FIXTURE_CAL = Path(__file__).parent / "fixtures" / "linkbase_calculation"
FIXTURE_DEF = Path(__file__).parent / "fixtures" / "linkbase_definition"
FIXTURE_PRE = Path(__file__).parent / "fixtures" / "linkbase_presentation"
FIXTURE_LAB = Path(__file__).parent / "fixtures" / "taxonomy_mini"


# ---------------------------------------------------------------------------
# error_class テスト: XML パースエラー時にカスタムクラスで raise される
# ---------------------------------------------------------------------------

MALFORMED_XML = b"<not valid xml"


class TestErrorClassCustomization:
    """error_class パラメータのテスト。"""

    def test_calculation_error_class(self):
        from xbrl_core.linkbase.calculation import parse_calculation_linkbase

        with pytest.raises(CustomParseError):
            parse_calculation_linkbase(MALFORMED_XML, error_class=CustomParseError)

    def test_definition_error_class(self):
        from xbrl_core.linkbase.definition import parse_definition_linkbase

        with pytest.raises(CustomParseError):
            parse_definition_linkbase(MALFORMED_XML, error_class=CustomParseError)

    def test_presentation_error_class(self):
        from xbrl_core.linkbase.presentation import parse_presentation_linkbase

        with pytest.raises(CustomParseError):
            parse_presentation_linkbase(MALFORMED_XML, error_class=CustomParseError)

    def test_label_error_class(self):
        from xbrl_core.linkbase.label import parse_label_linkbase

        with pytest.raises(CustomParseError):
            parse_label_linkbase(MALFORMED_XML, error_class=CustomParseError)

    def test_reference_error_class(self):
        from xbrl_core.linkbase.reference import parse_reference_linkbase

        with pytest.raises(CustomParseError):
            parse_reference_linkbase(MALFORMED_XML, error_class=CustomParseError)

    def test_footnotes_error_class(self):
        from xbrl_core.linkbase.footnotes import parse_footnote_links
        from xbrl_core.parser import RawFootnoteLink

        bad_link = RawFootnoteLink(xml="<not valid xml", source_line=1, role="")
        with pytest.raises(CustomParseError):
            parse_footnote_links([bad_link], error_class=CustomParseError)

    def test_units_error_class(self):
        from xbrl_core.units import structure_units
        from xbrl_core.parser import RawUnit

        bad_unit = RawUnit(unit_id="u1", xml="<not valid xml", source_line=1)
        with pytest.raises(CustomParseError):
            structure_units([bad_unit], error_class=CustomParseError)


# ---------------------------------------------------------------------------
# warning_class テスト: 警告発行時にカスタムクラスで warn される
# ---------------------------------------------------------------------------

# calculationLink に xlink:role がない XML → warning が出る
_CAL_NO_ROLE = b"""\
<?xml version="1.0" encoding="UTF-8"?>
<linkbase xmlns="http://www.xbrl.org/2003/linkbase"
          xmlns:xlink="http://www.w3.org/1999/xlink">
  <calculationLink>
    <loc xlink:type="locator" xlink:href="t.xsd#A" xlink:label="a"/>
  </calculationLink>
</linkbase>
"""

_DEF_NO_ROLE = b"""\
<?xml version="1.0" encoding="UTF-8"?>
<linkbase xmlns="http://www.xbrl.org/2003/linkbase"
          xmlns:xlink="http://www.w3.org/1999/xlink">
  <definitionLink>
    <loc xlink:type="locator" xlink:href="t.xsd#A" xlink:label="a"/>
  </definitionLink>
</linkbase>
"""

_PRE_NO_ROLE = b"""\
<?xml version="1.0" encoding="UTF-8"?>
<linkbase xmlns="http://www.xbrl.org/2003/linkbase"
          xmlns:xlink="http://www.w3.org/1999/xlink">
  <presentationLink>
    <loc xlink:type="locator" xlink:href="t.xsd#A" xlink:label="a"/>
  </presentationLink>
</linkbase>
"""


class TestWarningClassCustomization:
    """warning_class パラメータのテスト。"""

    def test_calculation_warning_class(self):
        from xbrl_core.linkbase.calculation import parse_calculation_linkbase

        with pytest.warns(CustomWarning):
            parse_calculation_linkbase(_CAL_NO_ROLE, warning_class=CustomWarning)

    def test_definition_warning_class(self):
        from xbrl_core.linkbase.definition import parse_definition_linkbase

        with pytest.warns(CustomWarning):
            parse_definition_linkbase(_DEF_NO_ROLE, warning_class=CustomWarning)

    def test_presentation_warning_class(self):
        from xbrl_core.linkbase.presentation import parse_presentation_linkbase

        with pytest.warns(CustomWarning):
            parse_presentation_linkbase(_PRE_NO_ROLE, warning_class=CustomWarning)


# ---------------------------------------------------------------------------
# concept_extractor テスト: カスタム抽出関数が使われる
# ---------------------------------------------------------------------------


class TestConceptExtractorCustomization:
    """concept_extractor パラメータのテスト。"""

    def test_calculation_concept_extractor(self):
        from xbrl_core.linkbase.calculation import parse_calculation_linkbase

        xml = (FIXTURE_CAL / "standard_pl.xml").read_bytes()
        # デフォルトでパースできることの確認（回帰テスト）
        lb = parse_calculation_linkbase(xml)
        assert len(lb.trees) >= 1

        # カスタム extractor でもパースできる
        lb2 = parse_calculation_linkbase(xml, concept_extractor=custom_concept_extractor)
        assert len(lb2.trees) >= 1

    def test_definition_concept_extractor(self):
        from xbrl_core.linkbase.definition import parse_definition_linkbase

        xml = (FIXTURE_DEF / "simple_bs.xml").read_bytes()
        lb = parse_definition_linkbase(xml)
        assert len(lb.trees) >= 1

        lb2 = parse_definition_linkbase(xml, concept_extractor=custom_concept_extractor)
        assert len(lb2.trees) >= 1

    def test_label_concept_extractor(self):
        from xbrl_core.linkbase.label import parse_label_linkbase

        lab_path = (
            FIXTURE_LAB / "taxonomy" / "jppfs" / "2025-11-01" / "label"
            / "jppfs_2025-11-01_lab.xml"
        )
        xml = lab_path.read_bytes()
        labels = parse_label_linkbase(xml)
        assert len(labels) > 0

        labels2 = parse_label_linkbase(xml, concept_extractor=custom_concept_extractor)
        assert len(labels2) > 0

    def test_presentation_concept_extractor(self):
        from xbrl_core.linkbase.presentation import parse_presentation_linkbase

        xml = (FIXTURE_PRE / "simple_bs.xml").read_bytes()
        trees = parse_presentation_linkbase(xml)
        assert len(trees) >= 1

        trees2 = parse_presentation_linkbase(xml, concept_extractor=custom_concept_extractor)
        assert len(trees2) >= 1


# ---------------------------------------------------------------------------
# ConceptExtractor 型エクスポートの確認
# ---------------------------------------------------------------------------


class TestConceptExtractorExport:
    """ConceptExtractor が xbrl_core からエクスポートされていることの確認。"""

    def test_importable(self):
        from xbrl_core import ConceptExtractor

        assert ConceptExtractor is not None
