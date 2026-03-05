"""xbrl_core.linkbase.reference のテスト。"""

import pytest

from xbrl_core.linkbase.reference import (
    ReferenceInfo,
    ReferencePart,
    parse_reference_linkbase,
)
from xbrl_core.errors import XbrlParseError


class TestParseReferenceLinkbase:
    """parse_reference_linkbase のテスト。"""

    def test_simple(self):
        xml = b"""<?xml version="1.0" encoding="UTF-8"?>
<linkbase xmlns="http://www.xbrl.org/2003/linkbase"
          xmlns:xlink="http://www.w3.org/1999/xlink"
          xmlns:ref="http://www.xbrl.org/2006/ref">
  <referenceLink xlink:type="extended" xlink:role="http://www.xbrl.org/2003/role/reference">
    <loc xlink:type="locator"
         xlink:href="test_2025-01-01.xsd#test_Revenue"
         xlink:label="loc_Revenue"/>
    <reference xlink:type="resource"
               xlink:label="ref_Revenue"
               xlink:role="http://www.xbrl.org/2003/role/reference">
      <ref:Name>IAS</ref:Name>
      <ref:Number>18</ref:Number>
    </reference>
    <referenceArc xlink:type="arc"
                  xlink:arcrole="http://www.xbrl.org/2003/arcrole/concept-reference"
                  xlink:from="loc_Revenue"
                  xlink:to="ref_Revenue"/>
  </referenceLink>
</linkbase>"""
        refs = parse_reference_linkbase(xml)
        assert len(refs) == 1
        ref = refs[0]
        assert ref.concept_name == "Revenue"
        assert len(ref.parts) == 2
        assert ref.parts[0].local_name == "Name"
        assert ref.parts[0].value == "IAS"
        assert ref.parts[1].local_name == "Number"
        assert ref.parts[1].value == "18"

    def test_empty(self):
        xml = b"""<?xml version="1.0" encoding="UTF-8"?>
<linkbase xmlns="http://www.xbrl.org/2003/linkbase"
          xmlns:xlink="http://www.w3.org/1999/xlink"/>"""
        refs = parse_reference_linkbase(xml)
        assert len(refs) == 0

    def test_malformed_raises(self):
        with pytest.raises(XbrlParseError):
            parse_reference_linkbase(b"<not valid")


class TestReferenceInfo:
    """ReferenceInfo のテスト。"""

    def test_fields(self):
        part = ReferencePart(local_name="Name", namespace="http://example.com", value="test")
        ref = ReferenceInfo(
            concept_href="test.xsd#test_Revenue",
            concept_name="Revenue",
            role="http://www.xbrl.org/2003/role/reference",
            parts=(part,),
        )
        assert ref.concept_name == "Revenue"
        assert ref.parts[0].value == "test"
