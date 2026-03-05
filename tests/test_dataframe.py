"""xbrl_core.dataframe のテスト。"""

import datetime
from decimal import Decimal


from xbrl_core.dataframe.facts import line_items_to_dataframe, _format_dimensions
from xbrl_core.dataframe.export import to_csv, to_parquet
from xbrl_core.models.financial import LineItem, LabelInfo, LabelSource
from xbrl_core.contexts import DimensionMember
from xbrl_core.periods import InstantPeriod, DurationPeriod


def _make_item(
    local_name: str = "NetSales",
    value: Decimal = Decimal(1000),
    period_type: str = "instant",
    dimensions: tuple[DimensionMember, ...] = (),
) -> LineItem:
    """テスト用 LineItem。"""
    if period_type == "instant":
        period = InstantPeriod(instant=datetime.date(2026, 3, 31))
    else:
        period = DurationPeriod(
            start_date=datetime.date(2025, 4, 1),
            end_date=datetime.date(2026, 3, 31),
        )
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
                text=f"Label for {local_name}",
                role="http://www.xbrl.org/2003/role/label",
                lang="en",
                source=LabelSource.FALLBACK,
            ),
        ),
        period=period,
        dimensions=dimensions,
        source_line=1,
        order=0,
    )


class TestLineItemsToDataframe:
    """line_items_to_dataframe のテスト。"""

    def test_basic(self):
        items = [_make_item()]
        df = line_items_to_dataframe(items)
        assert len(df) == 1
        assert "concept" in df.columns
        assert "label" in df.columns
        assert "value" in df.columns

    def test_label_column(self):
        items = [_make_item()]
        df = line_items_to_dataframe(items)
        assert df.iloc[0]["label"] == "Label for NetSales"

    def test_instant_period(self):
        items = [_make_item(period_type="instant")]
        df = line_items_to_dataframe(items)
        assert df.iloc[0]["period_type"] == "instant"
        assert df.iloc[0]["period_start"] is None

    def test_duration_period(self):
        items = [_make_item(period_type="duration")]
        df = line_items_to_dataframe(items)
        assert df.iloc[0]["period_type"] == "duration"
        assert df.iloc[0]["period_start"] == datetime.date(2025, 4, 1)

    def test_empty_items(self):
        df = line_items_to_dataframe([])
        assert len(df) == 0
        assert "concept" in df.columns

    def test_metadata(self):
        items = [_make_item()]
        df = line_items_to_dataframe(items, metadata={"source": "test"})
        assert df.attrs["source"] == "test"

    def test_no_consolidated_column(self):
        """xbrl_core DataFrame has no 'consolidated' column (EDINET-specific)."""
        items = [_make_item()]
        df = line_items_to_dataframe(items)
        assert "consolidated" not in df.columns

    def test_multiple_items(self):
        items = [_make_item("NetSales"), _make_item("CostOfSales")]
        df = line_items_to_dataframe(items)
        assert len(df) == 2


class TestFormatDimensions:
    """_format_dimensions のテスト。"""

    def test_empty_dimensions(self):
        item = _make_item()
        assert _format_dimensions(item) == ""

    def test_with_dimensions(self):
        dim = DimensionMember(
            axis="{http://example.com}ConsolidatedAxis",
            member="{http://example.com}ConsolidatedMember",
        )
        item = _make_item(dimensions=(dim,))
        result = _format_dimensions(item)
        assert "ConsolidatedAxis=ConsolidatedMember" in result


class TestExport:
    """export 関数のテスト。"""

    def test_to_csv(self, tmp_path):
        items = [_make_item()]
        df = line_items_to_dataframe(items)
        path = tmp_path / "test.csv"
        to_csv(df, path)
        assert path.exists()
        content = path.read_text(encoding="utf-8-sig")
        assert "NetSales" in content

    def test_to_parquet(self, tmp_path):
        items = [_make_item()]
        df = line_items_to_dataframe(items)
        path = tmp_path / "test.parquet"
        to_parquet(df, path)
        assert path.exists()
