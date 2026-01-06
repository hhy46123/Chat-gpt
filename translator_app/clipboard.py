from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Optional

from translator_app.notes import append_entry
from translator_app.translator import ClipboardTranslator, TranslationResult, TranslationError


@dataclass
class ClipboardEvent:
    text: str
    translation: TranslationResult


class ClipboardWatcher:
    def __init__(
        self,
        translator: Optional[ClipboardTranslator] = None,
        *,
        on_translation: Optional[Callable[[ClipboardEvent], None]] = None,
    ) -> None:
        self.translator = translator or ClipboardTranslator()
        self.on_translation = on_translation
        self._last_text: Optional[str] = None

    @staticmethod
    def _read_clipboard() -> str:
        try:
            import pyperclip  # type: ignore
        except ImportError:
            try:
                import tkinter as tk  # type: ignore
            except ImportError as exc:  # pragma: no cover - environment specific
                raise TranslationError(
                    "Clipboard access requires pyperclip or tkinter. Install pyperclip to enable watching."
                ) from exc

            root = tk.Tk()
            root.withdraw()
            try:
                return root.clipboard_get()
            finally:
                root.destroy()

        return pyperclip.paste()

    def _handle_translation(self, text: str, note: Optional[str]) -> TranslationResult:
        result = self.translator.translate(text)
        if note:
            append_entry(note, result)
        if self.on_translation:
            self.on_translation(ClipboardEvent(text=text, translation=result))
        return result

    def watch(self, *, note: Optional[str] = None, interval: float = 1.0) -> None:
        print("Watching clipboard. Copy text to translate (Ctrl+C to stop)...")
        try:
            while True:
                text = self._read_clipboard()
                if text and text != self._last_text:
                    self._last_text = text
                    try:
                        result = self._handle_translation(text, note)
                        print(
                            f"\nCaptured: {text}\n"
                            f"Language: {result.source_lang} -> {result.target_lang}\n"
                            f"Translation: {result.translated_text}\n"
                            + (f"Saved to note: {note}\n" if note else "")
                        )
                    except Exception as exc:  # pragma: no cover - runtime specific
                        print(f"Translation failed: {exc}")
                time.sleep(interval)
        except KeyboardInterrupt:  # pragma: no cover - runtime specific
            print("\nStopped watching clipboard.")
