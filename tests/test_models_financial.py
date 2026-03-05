"""xbrl_core.models.financial のテスト。"""

import datetime
from decimal import Decimal

from xbrl_core.models.financial import LabelSource, LabelInfo, LineItem
from xbrl_core.periods import InstantPeriod
from xbrl_core._linkbase_utils import ROLE_LABEL


class TestLabelSource:
    """LabelSource のテスト。"""

    def test_standard(self):
        assert LabelSource.STANDARD.value == "standard"

    def test_extension(self):
        assert LabelSource.EXTENSION.value == "extension"

    def test_fallback(self):
        assert LabelSource.FALLBACK.value == "fallback"


class TestLabelInfo:
    """LabelInfo のテスト。"""

    def test_creation(self):
        info = LabelInfo(
            text="Net sales",
            role=ROLE_LABEL,
            lang="en",
            source=LabelSource.STANDARD,
        )
        assert info.text == "Net sales"
        assert info.lang == "en"
        assert info.source == LabelSource.STANDARD


class TestLineItem:
    """LineItem のテスト。"""

    def _make_item(self, **overrides) -> LineItem:
        defaults = dict(
            concept="{http://example.com}Revenue",
            namespace_uri="http://example.com",
            local_name="Revenue",
            labels=(
                LabelInfo(text="売上高", role=ROLE_LABEL, lang="ja", source=LabelSource.STANDARD),
                LabelInfo(text="Revenue", role=ROLE_LABEL, lang="en", source=LabelSource.STANDARD),
            ),
            value=Decimal("1000000"),
            unit_ref="u1",
            decimals=0,
            context_id="ctx1",
            period=InstantPeriod(datetime.date(2025, 3, 31)),
            entity_id="E00001",
            dimensions=(),
            is_nil=False,
            source_line=10,
            order=0,
        )
        defaults.update(overrides)
        return LineItem(**defaults)

    def test_label_method_ja(self):
        item = self._make_item()
        assert item.label("ja") == "売上高"

    def test_label_method_en(self):
        item = self._make_item()
        assert item.label("en") == "Revenue"

    def test_label_method_missing_lang(self):
        item = self._make_item()
        assert item.label("fr") is None

    def test_label_method_with_role(self):
        item = self._make_item()
        assert item.label("ja", ROLE_LABEL) == "売上高"

    def test_frozen(self):
        item = self._make_item()
        import pytest
        with pytest.raises(AttributeError):
            item.value = Decimal("999")  # type: ignore[misc]
