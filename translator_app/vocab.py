from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from translator_app.translator import RelatedTerm, TranslationResult

VOCAB_DIR = Path("vocab")
VOCAB_FILE = VOCAB_DIR / "vocab.json"

CHECKBOX_STATES = ["none", "warn", "error"]  # cycles to mark repeated mistakes


@dataclass
class VocabEntry:
    id: int
    term_en: str
    term_ko: str
    pronunciation: str
    related: List[RelatedTerm]
    checkbox_state: str = "none"
    attempts: int = 0
    correct: int = 0

    @property
    def success_rate(self) -> float:
        if self.attempts == 0:
            return 0.0
        return round((self.correct / self.attempts) * 100, 1)

    def toggle_checkbox(self) -> None:
        idx = CHECKBOX_STATES.index(self.checkbox_state)
        self.checkbox_state = CHECKBOX_STATES[(idx + 1) % len(CHECKBOX_STATES)]

    def record_attempt(self, is_correct: bool) -> None:
        self.attempts += 1
        if is_correct:
            self.correct += 1


class VocabStore:
    def __init__(self, path: Path = VOCAB_FILE) -> None:
        self.path = path
        self._data: Dict[int, VocabEntry] = {}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._data = {}
            return
        with self.path.open("r", encoding="utf-8") as fh:
            raw = json.load(fh)
        self._data = {
            int(item["id"]): VocabEntry(
                id=int(item["id"]),
                term_en=item["term_en"],
                term_ko=item["term_ko"],
                pronunciation=item.get("pronunciation", ""),
                related=[RelatedTerm(**r) for r in item.get("related", [])],
                checkbox_state=item.get("checkbox_state", "none"),
                attempts=item.get("attempts", 0),
                correct=item.get("correct", 0),
            )
            for item in raw
        }

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = []
        for entry in self._data.values():
            data = asdict(entry)
            data["related"] = [asdict(r) for r in entry.related]
            payload.append(data)
        with self.path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)

    def _next_id(self) -> int:
        return (max(self._data.keys()) + 1) if self._data else 1

    def add_translation(self, result: TranslationResult) -> VocabEntry:
        if result.source_lang == "en":
            term_en, term_ko = result.original_text, result.translated_text
        else:
            term_en, term_ko = result.translated_text, result.original_text

        entry = VocabEntry(
            id=self._next_id(),
            term_en=term_en,
            term_ko=term_ko,
            pronunciation=result.pronunciation,
            related=result.related,
        )
        self._data[entry.id] = entry
        self._save()
        return entry

    def list_entries(self) -> Iterable[VocabEntry]:
        return sorted(self._data.values(), key=lambda e: e.id)

    def toggle_checkbox(self, entry_id: int) -> VocabEntry:
        entry = self._data.get(entry_id)
        if not entry:
            raise KeyError(f"No entry with id {entry_id}")
        entry.toggle_checkbox()
        self._save()
        return entry

    def record_attempt(self, entry_id: int, correct: bool) -> VocabEntry:
        entry = self._data.get(entry_id)
        if not entry:
            raise KeyError(f"No entry with id {entry_id}")
        entry.record_attempt(correct)
        self._save()
        return entry

    def reveal(self, entry_id: int) -> VocabEntry:
        entry = self._data.get(entry_id)
        if not entry:
            raise KeyError(f"No entry with id {entry_id}")
        return entry
