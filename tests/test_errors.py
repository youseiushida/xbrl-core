"""xbrl_core.errors のテスト。"""

import pytest

from xbrl_core.errors import XbrlError, XbrlParseError, XbrlValidationError, XbrlWarning


class TestXbrlError:
    """XbrlError のテスト。"""

    def test_basic_construction(self):
        err = XbrlError("XBRL_TEST_001", "something broke")
        assert err.code == "XBRL_TEST_001"
        assert err.context == {}
        assert "[XBRL_TEST_001]" in str(err)
        assert "something broke" in str(err)

    def test_with_context(self):
        err = XbrlError("XBRL_TEST_002", "parse failed", file="test.xbrl", line=42)
        assert err.code == "XBRL_TEST_002"
        assert err.context == {"file": "test.xbrl", "line": 42}
        assert "file='test.xbrl'" in str(err)
        assert "line=42" in str(err)

    def test_is_exception(self):
        assert issubclass(XbrlError, Exception)


class TestXbrlParseError:
    """XbrlParseError のテスト。"""

    def test_is_subclass_of_xbrl_error(self):
        assert issubclass(XbrlParseError, XbrlError)

    def test_can_be_raised_and_caught(self):
        with pytest.raises(XbrlParseError) as exc_info:
            raise XbrlParseError("XBRL_PARSE_001", "bad xml")
        assert exc_info.value.code == "XBRL_PARSE_001"

    def test_caught_as_xbrl_error(self):
        with pytest.raises(XbrlError):
            raise XbrlParseError("XBRL_PARSE_001", "bad xml")


class TestXbrlValidationError:
    """XbrlValidationError のテスト。"""

    def test_is_subclass_of_xbrl_error(self):
        assert issubclass(XbrlValidationError, XbrlError)


class TestXbrlWarning:
    """XbrlWarning のテスト。"""

    def test_is_user_warning(self):
        assert issubclass(XbrlWarning, UserWarning)

    def test_can_be_issued(self):
        with pytest.warns(XbrlWarning):
            import warnings
            warnings.warn("test warning", XbrlWarning)
