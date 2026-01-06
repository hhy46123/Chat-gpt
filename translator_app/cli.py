from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from translator_app.clipboard import ClipboardWatcher
from translator_app.notes import append_entry, list_notes
from translator_app.translator import ClipboardTranslator, TranslationError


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

    parser.print_help()
    return 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
