"""xbrl_core.periods のテスト。"""

import datetime

from xbrl_core.periods import InstantPeriod, DurationPeriod, Period


class TestInstantPeriod:
    """InstantPeriod のテスト。"""

    def test_creation(self):
        p = InstantPeriod(instant=datetime.date(2025, 3, 31))
        assert p.instant == datetime.date(2025, 3, 31)

    def test_frozen(self):
        p = InstantPeriod(instant=datetime.date(2025, 3, 31))
        import pytest
        with pytest.raises(AttributeError):
            p.instant = datetime.date(2026, 3, 31)  # type: ignore[misc]

    def test_equality(self):
        p1 = InstantPeriod(instant=datetime.date(2025, 3, 31))
        p2 = InstantPeriod(instant=datetime.date(2025, 3, 31))
        assert p1 == p2

    def test_hashable(self):
        p = InstantPeriod(instant=datetime.date(2025, 3, 31))
        assert hash(p) == hash(InstantPeriod(instant=datetime.date(2025, 3, 31)))


class TestDurationPeriod:
    """DurationPeriod のテスト。"""

    def test_creation(self):
        p = DurationPeriod(
            start_date=datetime.date(2024, 4, 1),
            end_date=datetime.date(2025, 3, 31),
        )
        assert p.start_date == datetime.date(2024, 4, 1)
        assert p.end_date == datetime.date(2025, 3, 31)

    def test_equality(self):
        p1 = DurationPeriod(datetime.date(2024, 4, 1), datetime.date(2025, 3, 31))
        p2 = DurationPeriod(datetime.date(2024, 4, 1), datetime.date(2025, 3, 31))
        assert p1 == p2


class TestPeriodUnion:
    """Period 型エイリアスのテスト。"""

    def test_instant_is_period(self):
        p: Period = InstantPeriod(instant=datetime.date(2025, 3, 31))
        assert isinstance(p, InstantPeriod)

    def test_duration_is_period(self):
        p: Period = DurationPeriod(datetime.date(2024, 4, 1), datetime.date(2025, 3, 31))
        assert isinstance(p, DurationPeriod)
