from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from translator_app.clipboard import ClipboardWatcher
from translator_app.notes import append_entry, list_notes
from translator_app.translator import ClipboardTranslator, TranslationError
from translator_app.vocab import VocabStore


def translate_text(text: str, note: Optional[str]) -> int:
    translator = ClipboardTranslator()
    try:
        result = translator.translate(text)
    except TranslationError as exc:
        print(f"Translation failed: {exc}")
        return 1

    print(f"{result.source_lang} -> {result.target_lang}: {result.translated_text}")
    if note:
        path = append_entry(note, result)
        print(f"Saved to note: {path}")
    return 0


def watch_clipboard(note: Optional[str], interval: float) -> int:
    watcher = ClipboardWatcher()
    watcher.watch(note=note, interval=interval)
    return 0


def show_notes() -> int:
    notes = list_notes()
    if not notes:
        print("No notes found. Translate something with --note to create one.")
        return 0

    print("Available notes:")
    for path in notes:
        print(f"- {Path(path).name}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Translate copied text and save to notes.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    translate_parser = subparsers.add_parser("translate", help="Translate a specific piece of text")
    translate_parser.add_argument("text", help="Text to translate (English or Korean)")
    translate_parser.add_argument("--note", help="Optional note file name to append the result", default=None)

    watch_parser = subparsers.add_parser("watch", help="Watch the clipboard and translate new entries")
    watch_parser.add_argument("--note", help="Optional note file name to append translations", default=None)
    watch_parser.add_argument("--interval", type=float, default=1.0, help="Polling interval in seconds")

    subparsers.add_parser("notes", help="List available translation notes")

    vocab_parser = subparsers.add_parser("vocab", help="Manage vocabulary list")
    vocab_sub = vocab_parser.add_subparsers(dest="v_command", required=True)

    vocab_add = vocab_sub.add_parser("add", help="Translate text and store in vocabulary")
    vocab_add.add_argument("text", help="Text to translate and store")

    vocab_sub.add_parser("list", help="List stored vocabulary with states")

    vocab_toggle = vocab_sub.add_parser("toggle", help="Cycle checkbox state for an entry")
    vocab_toggle.add_argument("id", type=int, help="Entry id to toggle")

    vocab_grade = vocab_sub.add_parser("grade", help="Record a correctness attempt for an entry")
    vocab_grade.add_argument("id", type=int, help="Entry id")
    vocab_grade.add_argument("result", choices=["O", "X"], help="O for correct, X for incorrect")

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "translate":
        return translate_text(args.text, args.note)
    if args.command == "watch":
        return watch_clipboard(args.note, args.interval)
    if args.command == "notes":
        return show_notes()
    if args.command == "vocab":
        store = VocabStore()
        if args.v_command == "add":
            translator = ClipboardTranslator()
            try:
                result = translator.translate(args.text)
            except TranslationError as exc:
                print(f"Translation failed: {exc}")
                return 1
            entry = store.add_translation(result)
            print(
                f"Added #{entry.id}: {entry.term_en} | {entry.term_ko} "
                f"(pronunciation: {entry.pronunciation})"
            )
            if entry.related:
                for rel in entry.related:
                    print(f"- {rel.kind}: {rel.value}")
            return 0
        if args.v_command == "list":
            entries = list(store.list_entries())
            if not entries:
                print("Vocabulary is empty. Add with: python -m translator_app vocab add \"text\"")
                return 0
            print("ID | EN | KO | State | Success%")
            for e in entries:
                print(f"{e.id} | {e.term_en} | {e.term_ko} | {e.checkbox_state} | {e.success_rate}")
            return 0
        if args.v_command == "toggle":
            try:
                entry = store.toggle_checkbox(args.id)
            except KeyError as exc:
                print(exc)
                return 1
            print(f"Entry #{entry.id} state -> {entry.checkbox_state}")
            return 0
        if args.v_command == "grade":
            correct = args.result.upper() == "O"
            try:
                entry = store.record_attempt(args.id, correct)
            except KeyError as exc:
                print(exc)
                return 1
            print(
                f"Entry #{entry.id} attempts={entry.attempts}, correct={entry.correct}, "
                f"success={entry.success_rate}%"
            )
            return 0

    parser.print_help()
    return 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
