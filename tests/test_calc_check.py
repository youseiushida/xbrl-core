"""xbrl_core.validation.calc_check のテスト。"""

from decimal import Decimal


from xbrl_core.validation.calc_check import (
    CalcValidationResult,
    ValidationIssue,
    validate_calculations,
    _compute_tolerance,
)
from xbrl_core.models.financial import LineItem, LabelInfo, LabelSource
from xbrl_core.linkbase.calculation import (
    CalculationArc,
    CalculationTree,
    CalculationLinkbase,
)
from xbrl_core.periods import InstantPeriod

import datetime

ROLE = "http://disclosure.edinet-fsa.go.jp/role/jppfs/rol_BalanceSheet"


def _make_item(
    local_name: str,
    value: Decimal,
    decimals: int | None = 0,
) -> LineItem:
    """テスト用 LineItem を作成する。"""
    return LineItem(
        concept=f"{{http://example.com}}{local_name}",
        namespace_uri="http://example.com",
        local_name=local_name,
        value=value,
        is_nil=False,
        context_id="ctx1",
        entity_id="E00001",
        unit_ref="JPY",
        decimals=decimals,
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


def _make_calc_linkbase() -> CalculationLinkbase:
    """テスト用 CalculationLinkbase を作成する。

    TotalAssets = CurrentAssets + FixedAssets (weight=1 each)
    """
    arcs = (
        CalculationArc(
            parent="TotalAssets",
            child="CurrentAssets",
            parent_href="test.xsd#TotalAssets",
            child_href="test.xsd#CurrentAssets",
            weight=1,
            order=1.0,
            role_uri=ROLE,
        ),
        CalculationArc(
            parent="TotalAssets",
            child="FixedAssets",
            parent_href="test.xsd#TotalAssets",
            child_href="test.xsd#FixedAssets",
            weight=1,
            order=2.0,
            role_uri=ROLE,
        ),
    )
    tree = CalculationTree(role_uri=ROLE, arcs=arcs, roots=("TotalAssets",))
    return CalculationLinkbase(source_path=None, trees={ROLE: tree})


class TestValidateCalculations:
    """validate_calculations のテスト。"""

    def test_valid_calculation(self):
        items = [
            _make_item("TotalAssets", Decimal(1000)),
            _make_item("CurrentAssets", Decimal(600)),
            _make_item("FixedAssets", Decimal(400)),
        ]
        calc = _make_calc_linkbase()
        result = validate_calculations(items, calc)
        assert result.is_valid is True
        assert result.checked_count == 1
        assert result.passed_count == 1
        assert result.error_count == 0

    def test_invalid_calculation(self):
        items = [
            _make_item("TotalAssets", Decimal(999)),
            _make_item("CurrentAssets", Decimal(600)),
            _make_item("FixedAssets", Decimal(400)),
        ]
        calc = _make_calc_linkbase()
        result = validate_calculations(items, calc)
        assert result.is_valid is False
        assert result.error_count == 1
        assert result.issues[0].parent_concept == "TotalAssets"
        assert result.issues[0].difference == Decimal(1)

    def test_missing_parent_skipped(self):
        items = [
            _make_item("CurrentAssets", Decimal(600)),
            _make_item("FixedAssets", Decimal(400)),
        ]
        calc = _make_calc_linkbase()
        result = validate_calculations(items, calc)
        assert result.skipped_count >= 1
        assert result.checked_count == 0

    def test_missing_child_skipped(self):
        items = [
            _make_item("TotalAssets", Decimal(1000)),
            _make_item("CurrentAssets", Decimal(600)),
            # FixedAssets is missing
        ]
        calc = _make_calc_linkbase()
        result = validate_calculations(items, calc)
        assert result.skipped_count >= 1
        assert result.checked_count == 0

    def test_role_uri_filter(self):
        items = [
            _make_item("TotalAssets", Decimal(1000)),
            _make_item("CurrentAssets", Decimal(600)),
            _make_item("FixedAssets", Decimal(400)),
        ]
        calc = _make_calc_linkbase()
        result = validate_calculations(items, calc, role_uri="http://nonexistent")
        assert result.checked_count == 0

    def test_empty_items(self):
        calc = _make_calc_linkbase()
        result = validate_calculations([], calc)
        assert result.skipped_count >= 1

    def test_str_representation(self):
        result = CalcValidationResult(
            issues=(),
            checked_count=5,
            passed_count=5,
            skipped_count=2,
        )
        s = str(result)
        assert "PASS" in s
        assert "checked=5" in s


class TestComputeTolerance:
    """_compute_tolerance のテスト。"""

    def test_all_zero_decimals(self):
        tol = _compute_tolerance(0, [0, 0])
        assert tol == Decimal("0.5")

    def test_negative_decimals(self):
        tol = _compute_tolerance(-6, [-6])
        assert tol == Decimal(500000)

    def test_mixed_decimals(self):
        tol = _compute_tolerance(0, [-3])
        assert tol == Decimal(500)

    def test_all_inf(self):
        tol = _compute_tolerance("INF", ["INF"])
        assert tol == Decimal(0)

    def test_all_none(self):
        tol = _compute_tolerance(None, [None])
        assert tol == Decimal(0)

    def test_positive_decimals(self):
        tol = _compute_tolerance(2, [2])
        assert tol == Decimal("0.005")


class TestCalcValidationResult:
    """CalcValidationResult のテスト。"""

    def test_is_valid_with_no_issues(self):
        r = CalcValidationResult(issues=(), checked_count=3, passed_count=3, skipped_count=0)
        assert r.is_valid is True

    def test_is_valid_with_warning_only(self):
        issue = ValidationIssue(
            role_uri=ROLE,
            parent_concept="X",
            expected=Decimal(100),
            actual=Decimal(99),
            difference=Decimal(1),
            tolerance=Decimal(0),
            severity="warning",
            message="test",
        )
        r = CalcValidationResult(issues=(issue,), checked_count=1, passed_count=0, skipped_count=0)
        assert r.is_valid is True
        assert r.warning_count == 1

    def test_is_valid_with_error(self):
        issue = ValidationIssue(
            role_uri=ROLE,
            parent_concept="X",
            expected=Decimal(100),
            actual=Decimal(99),
            difference=Decimal(1),
            tolerance=Decimal(0),
            severity="error",
            message="test",
        )
        r = CalcValidationResult(issues=(issue,), checked_count=1, passed_count=0, skipped_count=0)
        assert r.is_valid is False
        assert r.error_count == 1
