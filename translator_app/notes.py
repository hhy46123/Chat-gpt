from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from typing import Iterable, Optional

from translator_app.translator import TranslationResult

NOTES_DIR = Path("notes")


def ensure_notes_dir() -> Path:
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    return NOTES_DIR


def _safe_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "-", name.strip()) or "default"


def note_path(name: str) -> Path:
    ensure_notes_dir()
    return NOTES_DIR / f"{_safe_name(name)}.md"


def append_entry(note_name: str, result: TranslationResult, *, timestamp: Optional[dt.datetime] = None) -> Path:
    timestamp = timestamp or dt.datetime.now(tz=dt.timezone.utc)
    path = note_path(note_name)

    original = result.original_text.replace("|", "\\|")
    translated = result.translated_text.replace("|", "\\|")

    if not path.exists():
        header = "# Translation Notes\n\n" "| When | From | To | Original | Translation |\n" "| --- | --- | --- | --- | --- |\n"
        path.write_text(header, encoding="utf-8")

    line = (
        f"| {timestamp.isoformat()} | {result.source_lang} | {result.target_lang} | "
        f"{original} | {translated} |\n"
    )

    with path.open("a", encoding="utf-8") as fh:
        fh.write(line)

    return path


def list_notes() -> Iterable[Path]:
    ensure_notes_dir()
    return sorted(NOTES_DIR.glob("*.md"))
