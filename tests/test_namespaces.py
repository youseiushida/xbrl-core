"""xbrl_core._namespaces のテスト。"""

from xbrl_core._namespaces import (
    NS_XBRLI,
    NS_XBRLDI,
    NS_LINK,
    NS_XLINK,
    NS_XSI,
    NS_XML,
    NS_ISO4217,
    NS_XBRLDT,
    NS_NUM,
    NS_NONNUM,
    NS_UTR,
)


class TestNamespaceConstants:
    """名前空間定数のテスト。"""

    def test_xbrli(self):
        assert NS_XBRLI == "http://www.xbrl.org/2003/instance"

    def test_xbrldi(self):
        assert NS_XBRLDI == "http://xbrl.org/2006/xbrldi"

    def test_link(self):
        assert NS_LINK == "http://www.xbrl.org/2003/linkbase"

    def test_xlink(self):
        assert NS_XLINK == "http://www.w3.org/1999/xlink"

    def test_xsi(self):
        assert NS_XSI == "http://www.w3.org/2001/XMLSchema-instance"

    def test_xml(self):
        assert NS_XML == "http://www.w3.org/XML/1998/namespace"

    def test_iso4217(self):
        assert NS_ISO4217 == "http://www.xbrl.org/2003/iso4217"

    def test_xbrldt(self):
        assert NS_XBRLDT == "http://xbrl.org/2005/xbrldt"

    def test_num(self):
        assert NS_NUM == "http://www.xbrl.org/dtr/type/numeric"

    def test_nonnum(self):
        assert NS_NONNUM == "http://www.xbrl.org/dtr/type/non-numeric"

    def test_utr(self):
        assert NS_UTR == "http://www.xbrl.org/2009/utr"

    def test_all_constants_are_strings(self):
        for ns in [NS_XBRLI, NS_XBRLDI, NS_LINK, NS_XLINK, NS_XSI,
                    NS_XML, NS_ISO4217, NS_XBRLDT, NS_NUM, NS_NONNUM, NS_UTR]:
            assert isinstance(ns, str)
            assert ns.startswith("http")
