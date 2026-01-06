from __future__ import annotations

import pytest

from translator_app.translator import ClipboardTranslator, TranslationError


class DummyTranslated:
    def __init__(self, text: str) -> None:
        self.text = text


class DummyClient:
    def __init__(self) -> None:
        self.calls = []

    def translate(self, text: str, src: str, dest: str) -> DummyTranslated:
        self.calls.append({"text": text, "src": src, "dest": dest})
        return DummyTranslated(f"{text}-{dest}")


def test_detect_language_korean_and_english():
    translator = ClipboardTranslator(client=DummyClient())
    assert translator.detect_language("안녕하세요") == "ko"
    assert translator.detect_language("hello") == "en"


def test_translate_chooses_target_and_uses_client():
    client = DummyClient()
    translator = ClipboardTranslator(client=client)
    result = translator.translate("hello")

    assert client.calls == [{"text": "hello", "src": "en", "dest": "ko"}]
    assert result.translated_text == "hello-ko"
    assert result.target_lang == "ko"
    assert result.pronunciation == "h e l l o"
    kinds = [r.kind for r in result.related]
    assert kinds == ["noun", "verb", "idiom", "adj"]
    assert any("hello" in r.value for r in result.related)


def test_empty_text_raises_error():
    translator = ClipboardTranslator(client=DummyClient())
    with pytest.raises(TranslationError):
        translator.translate("   ")
