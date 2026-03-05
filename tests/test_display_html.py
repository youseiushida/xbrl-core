"""xbrl_core.display.html のテスト。"""

import datetime
from decimal import Decimal

from xbrl_core.display.html import to_html
from xbrl_core.display.statements import DisplayHint
from xbrl_core.models.financial import LineItem, LabelInfo, LabelSource
from xbrl_core.periods import InstantPeriod


def _make_item(local_name: str, value: Decimal) -> LineItem:
    """テスト用 LineItem。"""
    return LineItem(
        concept=f"{{http://example.com}}{local_name}",
        namespace_uri="http://example.com",
        local_name=local_name,
        value=value,
        is_nil=False,
        context_id="ctx1",
        entity_id="E00001",
        unit_ref="JPY",
        decimals=0,
        labels=(
            LabelInfo(
                text=local_name,
                role="http://www.xbrl.org/2003/role/label",
                lang="en",
                source=LabelSource.FALLBACK,
            ),
        ),
        period=InstantPeriod(instant=datetime.date(2026, 3, 31)),
        dimensions=(),
        source_line=None,
        order=0,
    )


class TestToHtml:
    """to_html のテスト。"""

    def test_basic_html(self):
        items = [_make_item("NetSales", Decimal(8000))]
        html = to_html(items)
        assert "<table" in html
        assert "NetSales" in html
        assert "8,000" in html

    def test_with_title(self):
        items = [_make_item("NetSales", Decimal(1000))]
        html = to_html(items, title="Balance Sheet")
        assert "Balance Sheet" in html
        assert "<caption>" in html

    def test_without_title(self):
        items = [_make_item("NetSales", Decimal(1000))]
        html = to_html(items)
        assert "<caption>" not in html

    def test_with_hints(self):
        items = [_make_item("NetSales", Decimal(8000))]
        hints = [
            DisplayHint(concept="Header", is_abstract=True, label="Section"),
            DisplayHint(concept="NetSales", depth=1),
        ]
        html = to_html(items, hints=hints)
        assert "abstract" in html
        assert "Section" in html

    def test_css_included(self):
        items = [_make_item("NetSales", Decimal(1000))]
        html = to_html(items)
        assert "xbrl-stmt" in html
        assert "<style" in html

    def test_html_escaping(self):
        items = [
            LineItem(
                concept="{http://example.com}Test",
                namespace_uri="http://example.com",
                local_name="Test",
                value="<script>alert(1)</script>",
                is_nil=False,
                context_id="ctx1",
                entity_id="E00001",
                unit_ref=None,
                decimals=None,
                labels=(
                    LabelInfo(text="Test<br>Label", role="http://www.xbrl.org/2003/role/label", lang="en", source=LabelSource.FALLBACK),
                ),
                period=InstantPeriod(instant=datetime.date(2026, 3, 31)),
                dimensions=(),
                source_line=None,
                order=0,
            )
        ]
        html = to_html(items)
        assert "<script>" not in html
        assert "&lt;script&gt;" in html
