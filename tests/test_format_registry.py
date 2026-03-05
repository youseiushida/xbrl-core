"""xbrl_core.ixbrl.format_registry のテスト。"""

from xbrl_core.ixbrl.format_registry import FormatRegistry


class TestFormatRegistry:
    """FormatRegistry のテスト。"""

    def test_builtin_numdotdecimal(self):
        reg = FormatRegistry()
        assert reg.apply("ixt:numdotdecimal", "8,225") == "8225"

    def test_builtin_numdotdecimal_with_decimal(self):
        reg = FormatRegistry()
        assert reg.apply("ixt:numdotdecimal", "1,234.56") == "1234.56"

    def test_builtin_numcommadecimal(self):
        reg = FormatRegistry()
        assert reg.apply("ixt:numcommadecimal", "1.234,56") == "1234.56"

    def test_builtin_booleantrue(self):
        reg = FormatRegistry()
        assert reg.apply("ixt:booleantrue", "○") == "true"

    def test_builtin_booleanfalse(self):
        reg = FormatRegistry()
        assert reg.apply("ixt:booleanfalse", "―") == "false"

    def test_unknown_format_passthrough(self):
        reg = FormatRegistry()
        assert reg.apply("ixt:unknownformat", "hello") == "hello"

    def test_register_custom_format(self):
        reg = FormatRegistry()
        reg.register("dateyearmonthdaycjk", lambda t: "2026-03-04")
        assert reg.apply("ixt:dateyearmonthdaycjk", "2026年3月4日") == "2026-03-04"

    def test_register_overwrites_builtin(self):
        reg = FormatRegistry()
        reg.register("numdotdecimal", lambda t: "CUSTOM")
        assert reg.apply("ixt:numdotdecimal", "8,225") == "CUSTOM"

    def test_has_format(self):
        reg = FormatRegistry()
        assert reg.has_format("ixt:numdotdecimal") is True
        assert reg.has_format("ixt:unknownxyz") is False

    def test_registered_names(self):
        reg = FormatRegistry()
        names = reg.registered_names
        assert "numdotdecimal" in names
        assert "numcommadecimal" in names
        assert "booleantrue" in names
        assert "booleanfalse" in names

    def test_case_insensitive(self):
        reg = FormatRegistry()
        assert reg.apply("ixt:NumDotDecimal", "1,000") == "1000"

    def test_no_prefix(self):
        reg = FormatRegistry()
        assert reg.apply("numdotdecimal", "2,500") == "2500"

    def test_register_raises_on_error(self):
        reg = FormatRegistry()

        def bad_format(text: str) -> str:
            raise ValueError("bad input")

        reg.register("badformat", bad_format)
        import pytest
        with pytest.raises(ValueError, match="bad input"):
            reg.apply("ixt:badformat", "test")
