from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Optional
from urllib import parse, request

try:
    from googletrans import Translator as GoogleTranslator  # type: ignore
except ImportError:  # pragma: no cover - handled in runtime
    GoogleTranslator = None  # type: ignore


@dataclass
class TranslationResult:
    original_text: str
    translated_text: str
    source_lang: str
    target_lang: str


class TranslationError(RuntimeError):
    """Raised when translation fails."""


class _HttpTranslator:
    @staticmethod
    def translate(text: str, src: str, dest: str):
        query = parse.urlencode(
            {"client": "gtx", "sl": src, "tl": dest, "dt": "t", "q": text}
        )
        url = f"https://translate.googleapis.com/translate_a/single?{query}"
        with request.urlopen(url) as resp:  # pragma: no cover - network specific
            data = json.loads(resp.read().decode("utf-8"))
        # Response structure: [[["translated text", "original text", ...], ...], ...]
        translated_text = data[0][0][0]
        return type("Obj", (), {"text": translated_text})


class ClipboardTranslator:
    def __init__(self, client: Optional[object] = None) -> None:
        if client is None:
            if GoogleTranslator is not None:
                client = GoogleTranslator()
            else:
                client = _HttpTranslator()
        self._client = client

    @staticmethod
    def detect_language(text: str) -> str:
        for char in text:
            if "\uac00" <= char <= "\ud7a3":
                return "ko"
        return "en"

    @staticmethod
    def target_language(source_lang: str) -> str:
        return "en" if source_lang == "ko" else "ko"

    def translate(self, text: str) -> TranslationResult:
        if not text.strip():
            raise TranslationError("Cannot translate an empty string.")

        source_lang = self.detect_language(text)
        target_lang = self.target_language(source_lang)

        try:
            translated = self._client.translate(text, src=source_lang, dest=target_lang)
        except Exception as exc:  # pragma: no cover - depends on network
            raise TranslationError(f"Translation failed: {exc}") from exc

        translated_text = getattr(translated, "text", None)
        if not translated_text:
            raise TranslationError("Translator did not return any text.")

        return TranslationResult(
            original_text=text,
            translated_text=translated_text,
            source_lang=source_lang,
            target_lang=target_lang,
        )
