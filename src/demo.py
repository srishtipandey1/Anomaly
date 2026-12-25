"""Demo comparing a Hindi control sentence with a leading "<" prefix.

Run with: python -m src.demo
"""

import argparse
import base64
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from src.stray_bracket import (
    CACHE_DIR,
    LANGUAGE,
    RAW_DIR,
    SENTENCE,
    SPEAKER,
    cache_key,
    env_values,
    payload_for,
    rest_call,
    save_audio,
)
from src.stt import MODEL as STT_MODEL
from src.stt import transcribe

try:
    import winsound
except ImportError:
    winsound = None

PREFIX = "<"
REPEAT = 1
MAX_TOTAL_CHARS = 100
CASES = [
    ("Control", "demo_control", SENTENCE),
    ('With "<" prefix', "demo_lt", PREFIX + SENTENCE),
]


def scrub(text, model_id, api_key):
    out = str(text)
    if api_key:
        out = out.replace(api_key, "[redacted]")
    if model_id:
        out = out.replace(model_id, "[redacted]")
    return out


def tts_cache_path(text):
    return CACHE_DIR / f"probe_{cache_key(payload_for(text), REPEAT)}.json"


def stt_cached(audio_bytes):
    fields = {"model": STT_MODEL, "mode": "transcribe", "language_code": LANGUAGE}
    digest = hashlib.sha256(
        json.dumps(
            {
                "fields": fields,
                "audio_sha256": hashlib.sha256(audio_bytes).hexdigest(),
                "repeat": REPEAT,
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()
    return (CACHE_DIR / f"stt_{digest}.json").exists()


def uncached_counts():
    tts_new = 0
    tts_chars = 0
    stt_new = 0
    for _, _, text in CASES:
        path = tts_cache_path(text)
        if not path.exists():
            tts_new += 1
            tts_chars += len(text)
            stt_new += 1
            continue
        saved = json.loads(path.read_text(encoding="utf-8"))
        audios = (saved.get("response_json") or {}).get("audios") or []
        if saved.get("status_code") == 200 and audios:
            if not stt_cached(base64.b64decode(audios[0])):
                stt_new += 1
    return tts_new, tts_chars, stt_new


def play_audio(path):
    if winsound is None:
        print("Audio playback is only available on Windows.")
        return
    try:
        winsound.PlaySound(str(path), winsound.SND_FILENAME)
    except RuntimeError as exc:
        print(f"Playback failed: {exc}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description='Play the control sentence and the "<" prefixed sentence.'
    )
    parser.add_argument("--yes", action="store_true", help="Skip the confirmation prompt.")
    parser.add_argument("--no-play", action="store_true", help="Skip audio playback.")
    args = parser.parse_args()

    total_chars = sum(len(text) for _, _, text in CASES)
    if total_chars > MAX_TOTAL_CHARS:
        print(f"Input has {total_chars} characters; limit is {MAX_TOTAL_CHARS}.")
        return 1

    model_id, api_key = env_values()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    tts_new, tts_chars, stt_new = uncached_counts()
    if tts_new or stt_new:
        print(
            f"Uncached calls to send: {tts_new} TTS ({tts_chars} chars, limit {MAX_TOTAL_CHARS}), "
            f"{stt_new} Saaras."
        )
        if not args.yes:
            answer = input("Proceed and send these requests? Type yes: ").strip().lower()
            if answer != "yes":
                print("Cancelled. No requests sent.")
                return 0

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    print(f"Speaker: {SPEAKER} ({LANGUAGE})")
    for title, label, text in CASES:
        print(f"\n== {title} ==")
        print(f"Input: {text}")
        try:
            stored = rest_call(label, text, REPEAT, model_id, api_key)
        except Exception as exc:  # noqa: BLE001
            print(f"TTS error: {scrub(exc, model_id, api_key)}")
            return 1

        warnings = json.dumps(stored.get("warnings"), ensure_ascii=False)
        print(f"Warnings: {scrub(warnings, model_id, api_key)}")

        if stored.get("status_code") != 200:
            err = stored.get("error_text") or stored.get("response_text")
            print(f"TTS HTTP {stored.get('status_code')}: {scrub(err, model_id, api_key)}")
            return 1

        audio_path = save_audio(stored, label, REPEAT, stamp)
        if not audio_path:
            print("TTS response contained no audio.")
            return 1

        if not args.no_play:
            play_audio(audio_path)

        try:
            stt = transcribe(audio_path, LANGUAGE, "transcribe", REPEAT)
        except Exception as exc:  # noqa: BLE001
            print(f"Saaras error: {scrub(exc, model_id, api_key)}")
            return 1

        print(f"Saaras transcript: {scrub(stt.get('transcript'), model_id, api_key)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
