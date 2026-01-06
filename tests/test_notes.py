from __future__ import annotations

import datetime as dt
from pathlib import Path

from translator_app import notes
from translator_app.translator import TranslationResult


class TempNoteEnv:
    def __init__(self, tmp_path: Path) -> None:
        self.tmp_path = tmp_path

    def __enter__(self):
        self.original_dir = notes.NOTES_DIR
        notes.NOTES_DIR = self.tmp_path
        return self

    def __exit__(self, exc_type, exc, tb):
        notes.NOTES_DIR = self.original_dir


def test_append_entry_creates_markdown_table(tmp_path):
    result = TranslationResult(
        original_text="hello",
        translated_text="안녕하세요",
        source_lang="en",
        target_lang="ko",
    )

    timestamp = dt.datetime(2024, 1, 1, 0, 0, tzinfo=dt.timezone.utc)

    with TempNoteEnv(tmp_path):
        path = notes.append_entry("daily", result, timestamp=timestamp)
        content = path.read_text(encoding="utf-8")

    assert "# Translation Notes" in content
    assert "hello" in content
    assert "안녕하세요" in content
    assert "2024-01-01T00:00:00+00:00" in content


def test_list_notes_returns_sorted_files(tmp_path):
    with TempNoteEnv(tmp_path):
        (tmp_path / "b.md").write_text("", encoding="utf-8")
        (tmp_path / "a.md").write_text("", encoding="utf-8")
        names = [p.name for p in notes.list_notes()]

    assert names == ["a.md", "b.md"]
