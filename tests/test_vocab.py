from __future__ import annotations

from pathlib import Path

from translator_app.translator import RelatedTerm, TranslationResult
from translator_app.vocab import CHECKBOX_STATES, VocabStore


def sample_result_en_to_ko() -> TranslationResult:
    return TranslationResult(
        original_text="test",
        translated_text="시험",
        source_lang="en",
        target_lang="ko",
        pronunciation="t e s t",
        related=[RelatedTerm(kind="noun", value="tests"), RelatedTerm(kind="verb", value="testing")],
    )


def test_add_translation_maps_languages(tmp_path: Path):
    store = VocabStore(path=tmp_path / "vocab.json")
    result = sample_result_en_to_ko()
    entry = store.add_translation(result)

    assert entry.term_en == "test"
    assert entry.term_ko == "시험"
    assert entry.pronunciation == "t e s t"
    assert len(list(store.list_entries())) == 1


def test_toggle_checkbox_cycles(tmp_path: Path):
    store = VocabStore(path=tmp_path / "vocab.json")
    entry = store.add_translation(sample_result_en_to_ko())

    for expected in CHECKBOX_STATES[1:] + [CHECKBOX_STATES[0]]:
        entry = store.toggle_checkbox(entry.id)
        assert entry.checkbox_state == expected


def test_record_attempt_updates_success_rate(tmp_path: Path):
    store = VocabStore(path=tmp_path / "vocab.json")
    entry = store.add_translation(sample_result_en_to_ko())

    store.record_attempt(entry.id, correct=True)
    store.record_attempt(entry.id, correct=False)
    store.record_attempt(entry.id, correct=True)

    updated = next(iter(store.list_entries()))
    assert updated.attempts == 3
    assert updated.correct == 2
    assert updated.success_rate == 66.7


def test_korean_source_maps_to_en_slot(tmp_path: Path):
    store = VocabStore(path=tmp_path / "vocab.json")
    result = TranslationResult(
        original_text="시험",
        translated_text="test",
        source_lang="ko",
        target_lang="en",
        pronunciation="시험",
        related=[],
    )
    entry = store.add_translation(result)

    assert entry.term_en == "test"
    assert entry.term_ko == "시험"
