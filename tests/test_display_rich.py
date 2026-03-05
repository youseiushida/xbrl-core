"""xbrl_core.display.rich のテスト。"""

import datetime
from decimal import Decimal

from xbrl_core.display.rich import render_statement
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


class TestRenderStatement:
    """render_statement のテスト。"""

    def test_returns_table(self):
        items = [_make_item("NetSales", Decimal(1000))]
        table = render_statement(items)
        assert table.row_count == 1

    def test_with_title(self):
        items = [_make_item("NetSales", Decimal(1000))]
        table = render_statement(items, title="Balance Sheet")
        assert table.title == "Balance Sheet"

    def test_multiple_items(self):
        items = [
            _make_item("NetSales", Decimal(8000)),
            _make_item("CostOfSales", Decimal(5000)),
            _make_item("GrossProfit", Decimal(3000)),
        ]
        table = render_statement(items)
        assert table.row_count == 3

    def test_none_value(self):
        item = LineItem(
            concept="{http://example.com}Test",
            namespace_uri="http://example.com",
            local_name="Test",
            value=None,
            is_nil=True,
            context_id="ctx1",
            entity_id="E00001",
            unit_ref=None,
            decimals=None,
            labels=(
                LabelInfo(text="Test", role="http://www.xbrl.org/2003/role/label", lang="en", source=LabelSource.FALLBACK),
            ),
            period=InstantPeriod(instant=datetime.date(2026, 3, 31)),
            dimensions=(),
            source_line=None,
            order=0,
        )
        table = render_statement([item])
        assert table.row_count == 1
