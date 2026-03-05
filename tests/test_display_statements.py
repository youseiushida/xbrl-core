"""xbrl_core.display.statements のテスト。"""

import datetime
from decimal import Decimal

import pytest

from xbrl_core.display.statements import (
    DisplayRow,
    DisplayHint,
    build_display_rows,
    render_hierarchical_statement,
)
from xbrl_core.models.financial import LineItem, LabelInfo, LabelSource
from xbrl_core.periods import InstantPeriod


def _make_item(
    local_name: str,
    value: Decimal | str | None = Decimal(1000),
    label_text: str | None = None,
) -> LineItem:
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
                text=label_text or local_name,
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


class TestBuildDisplayRows:
    """build_display_rows のテスト。"""

    def test_flat_display(self):
        items = [_make_item("NetSales"), _make_item("CostOfSales")]
        rows = build_display_rows(items)
        assert len(rows) == 2
        assert rows[0].concept == "NetSales"
        assert rows[0].depth == 0
        assert rows[0].is_abstract is False

    def test_with_hints(self):
        items = [_make_item("NetSales"), _make_item("CostOfSales")]
        hints = [
            DisplayHint(concept="IncomeStatementAbstract", depth=0, is_abstract=True, label="Income Statement"),
            DisplayHint(concept="NetSales", depth=1),
            DisplayHint(concept="CostOfSales", depth=1),
        ]
        rows = build_display_rows(items, hints=hints)
        assert len(rows) == 3
        assert rows[0].is_abstract is True
        assert rows[0].label == "Income Statement"
        assert rows[1].depth == 1
        assert rows[1].concept == "NetSales"

    def test_missing_item_skipped(self):
        items = [_make_item("NetSales")]
        hints = [
            DisplayHint(concept="NetSales", depth=0),
            DisplayHint(concept="NonExistent", depth=0),
        ]
        rows = build_display_rows(items, hints=hints)
        assert len(rows) == 1

    def test_unhinted_items_appended(self):
        items = [_make_item("NetSales"), _make_item("ExtraItem")]
        hints = [DisplayHint(concept="NetSales", depth=0)]
        rows = build_display_rows(items, hints=hints)
        assert len(rows) == 2
        assert rows[1].concept == "ExtraItem"
        assert rows[1].depth == 0

    def test_total_row(self):
        items = [_make_item("GrossProfit", Decimal(5000))]
        hints = [DisplayHint(concept="GrossProfit", depth=0, is_total=True)]
        rows = build_display_rows(items, hints=hints)
        assert rows[0].is_total is True

    def test_label_override(self):
        items = [_make_item("NetSales")]
        hints = [DisplayHint(concept="NetSales", depth=0, label="Custom Label")]
        rows = build_display_rows(items, hints=hints)
        assert rows[0].label == "Custom Label"


class TestDisplayRow:
    """DisplayRow のテスト。"""

    def test_frozen(self):
        row = DisplayRow(label="Test", value=Decimal(100), concept="X", depth=0, is_abstract=False, is_total=False)
        with pytest.raises(AttributeError):
            row.label = "changed"  # type: ignore[misc]


class TestRenderHierarchicalStatement:
    """render_hierarchical_statement のテスト。"""

    def test_returns_table(self):
        items = [_make_item("NetSales")]
        table = render_hierarchical_statement(items, title="Test")
        assert table.title == "Test"

    def test_with_hints(self):
        items = [_make_item("NetSales")]
        hints = [
            DisplayHint(concept="Header", is_abstract=True, label="Header"),
            DisplayHint(concept="NetSales", depth=1),
        ]
        table = render_hierarchical_statement(items, hints=hints)
        assert table.row_count == 2
