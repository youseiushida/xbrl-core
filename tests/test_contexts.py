"""xbrl_core.contexts のテスト。"""

import datetime

import pytest

from xbrl_core.contexts import (
    DimensionMember,
    StructuredContext,
    ContextCollection,
    structure_contexts,
)
from xbrl_core.periods import InstantPeriod, DurationPeriod
from xbrl_core.parser import RawContext


def _make_raw_context(
    context_id: str,
    instant: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    entity_id: str = "E00001",
    dimensions: list[tuple[str, str, str, str]] | None = None,
) -> RawContext:
    """テスト用 RawContext を構築する。"""
    ns_xbrli = "http://www.xbrl.org/2003/instance"
    ns_xbrldi = "http://xbrl.org/2006/xbrldi"

    if instant:
        period_xml = f"<xbrli:period><xbrli:instant>{instant}</xbrli:instant></xbrli:period>"
    else:
        period_xml = (
            f"<xbrli:period>"
            f"<xbrli:startDate>{start_date}</xbrli:startDate>"
            f"<xbrli:endDate>{end_date}</xbrli:endDate>"
            f"</xbrli:period>"
        )

    dim_xml = ""
    if dimensions:
        dim_parts = []
        for prefix_axis, local_axis, prefix_member, local_member in dimensions:
            ns_attrs = f'xmlns:{prefix_axis}="http://example.com/{prefix_axis}"'
            if prefix_member != prefix_axis:
                ns_attrs += f' xmlns:{prefix_member}="http://example.com/{prefix_member}"'
            dim_parts.append(
                f'<xbrldi:explicitMember {ns_attrs} '
                f'dimension="{prefix_axis}:{local_axis}">{prefix_member}:{local_member}</xbrldi:explicitMember>'
            )
        dim_xml = f"<xbrli:scenario>{''.join(dim_parts)}</xbrli:scenario>"

    xml = (
        f'<xbrli:context id="{context_id}" '
        f'xmlns:xbrli="{ns_xbrli}" xmlns:xbrldi="{ns_xbrldi}">'
        f"<xbrli:entity><xbrli:identifier scheme=\"http://example.com\">{entity_id}</xbrli:identifier></xbrli:entity>"
        f"{period_xml}{dim_xml}</xbrli:context>"
    )
    return RawContext(context_id=context_id, source_line=1, xml=xml)


class TestStructureContexts:
    """structure_contexts のテスト。"""

    def test_instant_context(self):
        raw = _make_raw_context("ctx1", instant="2025-03-31")
        result = structure_contexts([raw])
        assert "ctx1" in result
        ctx = result["ctx1"]
        assert isinstance(ctx.period, InstantPeriod)
        assert ctx.period.instant == datetime.date(2025, 3, 31)
        assert ctx.entity_id == "E00001"
        assert ctx.is_instant is True
        assert ctx.is_duration is False

    def test_duration_context(self):
        raw = _make_raw_context("ctx2", start_date="2024-04-01", end_date="2025-03-31")
        result = structure_contexts([raw])
        ctx = result["ctx2"]
        assert isinstance(ctx.period, DurationPeriod)
        assert ctx.period.start_date == datetime.date(2024, 4, 1)
        assert ctx.period.end_date == datetime.date(2025, 3, 31)

    def test_context_with_dimensions(self):
        raw = _make_raw_context(
            "ctx3",
            instant="2025-03-31",
            dimensions=[("dim", "MyAxis", "dim", "MyMember")],
        )
        result = structure_contexts([raw])
        ctx = result["ctx3"]
        assert ctx.has_dimensions is True
        assert len(ctx.dimensions) == 1
        assert ctx.dimensions[0].axis == "{http://example.com/dim}MyAxis"

    def test_none_context_id_skipped(self):
        raw = RawContext(context_id=None, source_line=1, xml="<dummy/>")
        result = structure_contexts([raw])
        assert len(result) == 0


class TestStructuredContextProperties:
    """StructuredContext のプロパティテスト。"""

    def test_dimension_dict(self):
        ctx = StructuredContext(
            context_id="ctx1",
            period=InstantPeriod(datetime.date(2025, 3, 31)),
            entity_id="E00001",
            dimensions=(DimensionMember(axis="{ns}Axis1", member="{ns}Member1"),),
            source_line=1,
        )
        d = ctx.dimension_dict
        assert d == {"{ns}Axis1": "{ns}Member1"}

    def test_has_dimension(self):
        ctx = StructuredContext(
            context_id="ctx1",
            period=InstantPeriod(datetime.date(2025, 3, 31)),
            entity_id="E00001",
            dimensions=(DimensionMember(axis="{ns}Axis1", member="{ns}Member1"),),
            source_line=1,
        )
        assert ctx.has_dimension("{ns}Axis1") is True
        assert ctx.has_dimension("{ns}Axis2") is False

    def test_get_dimension_member(self):
        ctx = StructuredContext(
            context_id="ctx1",
            period=InstantPeriod(datetime.date(2025, 3, 31)),
            entity_id="E00001",
            dimensions=(DimensionMember(axis="{ns}Axis1", member="{ns}Member1"),),
            source_line=1,
        )
        assert ctx.get_dimension_member("{ns}Axis1") == "{ns}Member1"
        assert ctx.get_dimension_member("{ns}Axis2") is None


class TestContextCollection:
    """ContextCollection のテスト。"""

    @pytest.fixture()
    def collection(self) -> ContextCollection:
        ctxs = {
            "c1": StructuredContext(
                context_id="c1",
                period=InstantPeriod(datetime.date(2025, 3, 31)),
                entity_id="E1", dimensions=(), source_line=1,
            ),
            "c2": StructuredContext(
                context_id="c2",
                period=DurationPeriod(datetime.date(2024, 4, 1), datetime.date(2025, 3, 31)),
                entity_id="E1", dimensions=(), source_line=2,
            ),
            "c3": StructuredContext(
                context_id="c3",
                period=InstantPeriod(datetime.date(2024, 3, 31)),
                entity_id="E1",
                dimensions=(DimensionMember(axis="{ns}Axis", member="{ns}Mem"),),
                source_line=3,
            ),
        }
        return ContextCollection(ctxs)

    def test_len(self, collection):
        assert len(collection) == 3

    def test_iter(self, collection):
        assert sum(1 for _ in collection) == 3

    def test_contains(self, collection):
        assert "c1" in collection
        assert "c99" not in collection

    def test_getitem(self, collection):
        assert collection["c1"].context_id == "c1"

    def test_get(self, collection):
        assert collection.get("c1") is not None
        assert collection.get("c99") is None

    def test_filter_instant(self, collection):
        filtered = collection.filter_instant()
        assert len(filtered) == 2

    def test_filter_duration(self, collection):
        filtered = collection.filter_duration()
        assert len(filtered) == 1

    def test_filter_no_dimensions(self, collection):
        filtered = collection.filter_no_dimensions()
        assert len(filtered) == 2

    def test_filter_by_dimension(self, collection):
        filtered = collection.filter_by_dimension("{ns}Axis")
        assert len(filtered) == 1

    def test_latest_instant_period(self, collection):
        p = collection.latest_instant_period
        assert p is not None
        assert p.instant == datetime.date(2025, 3, 31)

    def test_latest_duration_period(self, collection):
        p = collection.latest_duration_period
        assert p is not None
        assert p.end_date == datetime.date(2025, 3, 31)

    def test_repr(self, collection):
        r = repr(collection)
        assert "ContextCollection" in r
        assert "total=3" in r
