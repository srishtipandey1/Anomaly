"""Speech-to-text client using Saaras (saaras:v4).

Public docs: POST https://api.sarvam.ai/speech-to-text, multipart/form-data.
REST max audio duration: 30 seconds per request.
"""

import argparse
import hashlib
import json
import os
import sys
import time
import wave
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

API_URL = "https://api.sarvam.ai/speech-to-text"
MODEL = "saaras:v4"
MAX_SECONDS = 30.0
TIMEOUT = 90.0


def transcribe(audio_path, language_code="hi-IN", mode="transcribe", repeat=1):
    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is not set.")
    path = Path(audio_path)
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError("Audio file is missing or empty.")
    audio = path.read_bytes()
    duration = None
    if path.suffix.lower() == ".wav":
        with wave.open(str(path), "rb") as wav:
            duration = round(wav.getnframes() / wav.getframerate(), 2)
        if duration > MAX_SECONDS:
            raise ValueError(f"Audio is {duration}s. REST limit is {MAX_SECONDS}s.")
    if mode not in {"transcribe", "translate", "verbatim", "translit", "codemix"}:
        raise ValueError("Unsupported mode.")

    fields = {"model": MODEL, "mode": mode, "language_code": language_code}
    digest = hashlib.sha256(
        json.dumps(
            {
                "fields": fields,
                "audio_sha256": hashlib.sha256(audio).hexdigest(),
                "repeat": repeat,
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()
    raw_dir = ROOT / "data" / "raw"
    cache_dir = raw_dir / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = cache_dir / f"stt_{digest}.json"

    cached = False
    if cache_path.exists():
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        response = saved["response"]
        latency_ms = saved["latency_ms"]
        cached = True
    else:
        headers = {"api-subscription-key": api_key}
        response = None
        latency_ms = None
        for attempt in range(4):
            started = time.perf_counter()
            result = httpx.post(
                API_URL,
                headers=headers,
                data=fields,
                files={"file": (path.name, audio, "audio/wav")},
                timeout=TIMEOUT,
            )
            latency_ms = round((time.perf_counter() - started) * 1000, 1)
            if result.status_code == 200:
                response = result.json()
                break
            if result.status_code in (429, 503, 504) and attempt < 3:
                retry_after = result.headers.get("Retry-After")
                try:
                    delay = float(retry_after)
                except (TypeError, ValueError):
                    delay = 2.0 ** attempt
                time.sleep(delay)
                continue
            raise RuntimeError(
                f"STT request failed with HTTP {result.status_code}: {result.text[:500]}"
            )
        cache_path.write_text(
            json.dumps({"response": response, "latency_ms": latency_ms}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    request_id = response.get("request_id") or "no-request-id"
    stem = f"stt_{stamp}_{request_id}_r{repeat}"
    output = {
        "timestamp_utc": stamp,
        "audio_file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name,
        "duration_s": duration,
        "model": MODEL,
        "mode": mode,
        "language_code_requested": language_code,
        "repeat": repeat,
        "latency_ms": latency_ms,
        "cached": cached,
        "request_id": response.get("request_id"),
        "transcript": response.get("transcript"),
        "language_code": response.get("language_code"),
        "language_probability": response.get("language_probability"),
        "response_fields": sorted(response.keys()),
        "raw_response": response,
    }
    out_path = raw_dir / f"{stem}.json"
    out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    output["output_path"] = str(out_path)
    return output


def main():
    parser = argparse.ArgumentParser(description="Transcribe audio with Saaras (saaras:v4).")
    parser.add_argument("audio")
    parser.add_argument("--lang", default="hi-IN")
    parser.add_argument("--mode", default="transcribe")
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()

    path = Path(args.audio)
    duration = None
    if path.is_file() and path.suffix.lower() == ".wav":
        with wave.open(str(path), "rb") as wav:
            duration = round(wav.getnframes() / wav.getframerate(), 2)
    print(f"Audio: {args.audio}")
    print(f"Duration: {duration}s / {MAX_SECONDS}s limit")
    print(f"Estimated usage: 1 REST transcription request, model {MODEL}, mode {args.mode}, lang {args.lang}")
    if duration is not None and duration > MAX_SECONDS:
        print("Over the audio duration limit.")
        return 1
    answer = input("Proceed and send this request? Type yes: ").strip().lower()
    if answer != "yes":
        print("Cancelled. No request sent.")
        return 0
    try:
        result = transcribe(args.audio, args.lang, args.mode, args.repeat)
    except Exception as exc:
        print(f"Error: {exc}")
        return 1
    print(f"Output: {result['output_path']}")
    print(f"Latency ms: {result['latency_ms']}")
    print(f"Request ID: {result['request_id']}")
    print(f"Transcript: {result['transcript']}")
    print(f"Language: {result['language_code']}")
    print(f"Response fields: {result['response_fields']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
