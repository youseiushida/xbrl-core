"""xbrl_core.text.clean のテスト。"""

from xbrl_core.text.clean import clean_html


class TestCleanHtml:
    """clean_html のテスト。"""

    def test_plain_text(self):
        assert clean_html("hello world") == "hello world"

    def test_empty_input(self):
        assert clean_html("") == ""
        assert clean_html("   ") == ""

    def test_br_to_newline(self):
        result = clean_html("line1<br/>line2")
        assert "line1" in result
        assert "line2" in result
        assert "\n" in result

    def test_p_tags(self):
        result = clean_html("<p>paragraph1</p><p>paragraph2</p>")
        assert "paragraph1" in result
        assert "paragraph2" in result

    def test_table_structure(self):
        html = "<table><tr><td>a</td><td>b</td></tr><tr><td>c</td><td>d</td></tr></table>"
        result = clean_html(html)
        assert "a" in result
        assert "b" in result
        assert "\t" in result  # tab between cells

    def test_script_removed(self):
        result = clean_html("<p>visible</p><script>alert('x')</script><p>also visible</p>")
        assert "visible" in result
        assert "alert" not in result

    def test_style_removed(self):
        result = clean_html("<p>text</p><style>.cls{color:red}</style>")
        assert "text" in result
        assert "color" not in result

    def test_img_removed(self):
        result = clean_html('<p>before</p><img src="x.png"/><p>after</p>')
        assert "before" in result
        assert "after" in result
        assert "x.png" not in result

    def test_multiple_newlines_normalized(self):
        result = clean_html("<p>a</p><p></p><p></p><p></p><p>b</p>")
        # 3+ consecutive newlines should be reduced
        assert "\n\n\n" not in result

    def test_none_input(self):
        assert clean_html(None) == ""  # type: ignore[arg-type]
