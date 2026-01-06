# Chat-gpt Translation Helper

A lightweight clipboard translation helper. Copy any English or Korean text and it will translate to the opposite language and optionally log the pair in a Markdown note.

## Features
- Auto-detects whether copied text is English or Korean and translates to the other language.
- Clipboard watcher that translates new copies automatically.
- Save translations into Markdown notes for easy review.
- CLI commands for one-off translations and listing your notes.

## Getting Started

1. Create and activate a virtual environment (optional but recommended).
2. Install the test dependency (runtime code uses only the standard library):
   ```bash
   pip install -r requirements.txt
   ```
3. For clipboard convenience and potentially better translation quality, optionally install:
   ```bash
   pip install pyperclip googletrans==4.0.0-rc1
   ```

## Usage

Translate a single piece of text and store it in a note named `vocab`:
```bash
python -m translator_app translate "hello" --note vocab
```

Watch the clipboard, translate new copies automatically, and save them to `daily`:
```bash
python -m translator_app watch --note daily --interval 1.5
```

List available notes:
```bash
python -m translator_app notes
```

Notes are stored as Markdown files in the `notes/` directory so you can open them with any editor.

### Clipboard and translation notes
- Clipboard watching uses `pyperclip` when installed, otherwise falls back to the standard-library `tkinter` clipboard APIs. Install `pyperclip` if you see clipboard-related errors.
- Translation defaults to a lightweight call to Google Translate's public endpoint (requires an internet connection). If you install `googletrans`, it will be used instead.

## Running Tests
```bash
python -m pytest
```
