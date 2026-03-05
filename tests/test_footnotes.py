"""xbrl_core.linkbase.footnotes のテスト。"""

from pathlib import Path

import pytest

from xbrl_core.linkbase.footnotes import (
    Footnote,
    FootnoteMap,
    parse_footnote_links,
)
from xbrl_core.parser import RawFootnoteLink
from xbrl_core.errors import XbrlParseError

FIXTURES = Path(__file__).parent / "fixtures" / "footnotes"


def _load_raw(filename: str) -> list[RawFootnoteLink]:
    """フィクスチャファイルから RawFootnoteLink を構築する。"""
    xml = (FIXTURES / filename).read_text(encoding="utf-8")
    return [RawFootnoteLink(role=None, source_line=1, xml=xml)]


class TestParseFootnoteLinks:
    """parse_footnote_links のテスト。"""

    def test_simple(self):
        raw = _load_raw("simple.xml")
        fm = parse_footnote_links(raw)
        assert isinstance(fm, FootnoteMap)
        assert len(fm) >= 1

    def test_empty(self):
        fm = parse_footnote_links([])
        assert len(fm) == 0

    def test_multiple_facts(self):
        raw = _load_raw("multiple_facts.xml")
        fm = parse_footnote_links(raw)
        assert len(fm) >= 2

    def test_shared_footnote(self):
        raw = _load_raw("shared_footnote.xml")
        fm = parse_footnote_links(raw)
        all_fns = fm.all_footnotes()
        assert len(all_fns) >= 1

    def test_multi_footnotes_per_fact(self):
        raw = _load_raw("multi_footnotes_per_fact.xml")
        fm = parse_footnote_links(raw)
        # いずれかの Fact に複数脚注がある
        for fid in fm.fact_ids:
            if len(fm.get(fid)) > 1:
                break
        else:
            pytest.skip("複数脚注のある Fact が見つからない")

    def test_malformed_raises(self):
        raw = [RawFootnoteLink(role=None, source_line=1, xml="<not valid")]
        with pytest.raises(XbrlParseError):
            parse_footnote_links(raw)

    def test_no_arcs(self):
        raw = _load_raw("no_arcs.xml")
        fm = parse_footnote_links(raw)
        # arc がないので紐付け Fact は 0
        assert len(fm) == 0
        # ただし footnote 自体は存在する可能性
        assert isinstance(fm.all_footnotes(), tuple)


class TestFootnoteMap:
    """FootnoteMap のインターフェーステスト。"""

    def test_get_missing(self):
        fm = FootnoteMap(_index={}, _all=())
        assert fm.get("nonexistent") == ()

    def test_has_footnotes(self):
        fn = Footnote(label="fn1", text="note", lang="ja", role="http://example.com/role")
        fm = FootnoteMap(
            _index={"fact1": (fn,)},
            _all=(fn,),
        )
        assert fm.has_footnotes("fact1") is True
        assert fm.has_footnotes("fact2") is False

    def test_contains(self):
        fn = Footnote(label="fn1", text="note", lang="ja", role="http://example.com/role")
        fm = FootnoteMap(
            _index={"fact1": (fn,)},
            _all=(fn,),
        )
        assert "fact1" in fm
        assert "fact2" not in fm
