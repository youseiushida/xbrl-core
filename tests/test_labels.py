"""xbrl_core.labels のテスト。"""

from collections.abc import Sequence

from xbrl_core.labels import LabelResolver
from xbrl_core.models.financial import LabelInfo, LabelSource
from xbrl_core._linkbase_utils import ROLE_LABEL


class _DummyResolver:
    """テスト用の LabelResolver 実装。"""

    def resolve(
        self,
        concept_qname: str,
        lang: str,
        role: str = ROLE_LABEL,
    ) -> LabelInfo | None:
        if concept_qname == "{http://example.com}Revenue" and lang == "en":
            return LabelInfo(
                text="Revenue",
                role=role,
                lang=lang,
                source=LabelSource.STANDARD,
            )
        return None

    def resolve_batch(
        self,
        concept_qnames: Sequence[str],
        lang: str,
        role: str = ROLE_LABEL,
    ) -> dict[str, LabelInfo | None]:
        return {qn: self.resolve(qn, lang, role) for qn in concept_qnames}


class TestLabelResolverProtocol:
    """LabelResolver Protocol のテスト。"""

    def test_dummy_is_label_resolver(self):
        resolver = _DummyResolver()
        assert isinstance(resolver, LabelResolver)

    def test_resolve(self):
        resolver = _DummyResolver()
        result = resolver.resolve("{http://example.com}Revenue", "en")
        assert result is not None
        assert result.text == "Revenue"

    def test_resolve_none(self):
        resolver = _DummyResolver()
        result = resolver.resolve("{http://example.com}Unknown", "en")
        assert result is None

    def test_resolve_batch(self):
        resolver = _DummyResolver()
        result = resolver.resolve_batch(
            ["{http://example.com}Revenue", "{http://example.com}Unknown"],
            "en",
        )
        assert result["{http://example.com}Revenue"] is not None
        assert result["{http://example.com}Unknown"] is None
