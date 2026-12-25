# Anomaly

Bug-hunting harness for Sarvam's latest TTS model (`sarvam-latest-tts`).
It finds reproducible failures, shrinks them to small inputs, and measures failure rates.

## Setup

Use Python 3.11 and a local virtual environment.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill `.env` with your own values. Never commit `.env`.

Variables:

- `SARVAM_API_KEY`: your Sarvam API key.
- `TTS_MODEL_ID`: the model ID for Sarvam's latest TTS model.

## Layout

- `src/`: source code.
- `scripts/`: helper scripts, including the leak check.
- `data/`: local data. `data/raw/` holds raw audio and responses and is not committed.
- `private/`: private notes, such as `private/forbidden.txt` for the leak check. Not committed.
- `docs/private/`: private API notes. Not committed.

## Leak check hooks

`scripts/check_leaks.py` reads the strings in `private/forbidden.txt` and checks
staged files and the commit message, case-insensitively. It fails on any match.
It is installed as the git `pre-commit` and `commit-msg` hooks.

The `commit-msg` hook also rejects messages with more than one line or with
`Co-authored-by`.

## TTS client

`src/tts.py` has one `synthesize()` function. It reads the model ID only from
`TTS_MODEL_ID`, enforces the 500 character limit (tags included), caches each
response by a hash of the request and repeat number, and saves audio plus
latency, request ID and warnings under `data/raw/`.

```powershell
.venv\Scripts\python.exe src/tts.py "नमस्ते" --lang hi-IN --speaker aparna_en_companion
```

The command prints the text and its character count and waits for `yes` before
it calls the API.

## Rules

- Never commit `.env` or print its values.
- Never push from this repo.
- Commit messages are one plain line.
