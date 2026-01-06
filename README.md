# Chat-gpt Translation Helper

A lightweight clipboard translation helper. Copy any English or Korean text and it will translate to the opposite language and optionally log the pair in a Markdown note.

## Features
- Auto-detects whether copied text is English or Korean and translates to the other language.
- Clipboard watcher that translates new copies automatically.
- Provides pronunciation (spelled-out for English, text as-is for Korean) and related forms (noun/verb/idiom/adj hints).
- Save translations into Markdown notes for easy review.
- Build a vocabulary list that always stores English on the left and Korean on the right, with checkbox states and success-rate tracking.
- CLI commands for one-off translations, clipboard watching, listing notes, and managing your vocabulary.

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

### Vocabulary workflow (checkboxes, 가림막/정답 체크, 성공률)
- 번역을 바로 단어장에 추가:
  ```bash
  python -m translator_app vocab add "hello"
  ```
  - 영어/한국어를 자동 감지하여 영어는 왼쪽, 한국어는 오른쪽 컬럼에 저장합니다.
  - 발음 표기(영어는 철자 단위)와 관련 형태(명사/동사/숙어/형용사)도 함께 저장합니다.
- 단어장 목록 확인:
  ```bash
  python -m translator_app vocab list
  ```
  - 각 행에는 ID, EN, KO, 체크박스 상태, 성공률(%)이 표시됩니다.
- 오답 체크용 체크박스 상태 순환(색상 대신 상태 문자열):
  ```bash
  python -m translator_app vocab toggle 3
  ```
- 가림막을 열고 맞았는지/틀렸는지 기록한다고 가정하고, 시도 결과를 반영:
  ```bash
  # O: 정답, X: 오답
  python -m translator_app vocab grade 3 O
  python -m translator_app vocab grade 3 X
  ```
  - 시도/정답 횟수를 누적해 성공률을 계산하고 표시합니다.

### Clipboard and translation notes
- Clipboard watching uses `pyperclip` when installed, otherwise falls back to the standard-library `tkinter` clipboard APIs. Install `pyperclip` if you see clipboard-related errors.
- Translation defaults to a lightweight call to Google Translate's public endpoint (requires an internet connection). If you install `googletrans`, it will be used instead.

## Running Tests
```bash
python -m pytest
```
