"""TTS client for Sarvam's latest TTS model (sarvam-latest-tts).

The model ID is read only from TTS_MODEL_ID. Saved data never contains it.
"""

import argparse
import base64
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

API_URL = "https://api.sarvam.ai/text-to-speech"
MAX_CHARS = 500
TIMEOUT = 90.0
SAMPLES = {8000, 16000, 22050, 24000, 32000, 44100, 48000}
CODECS = {"wav", "mp3", "aac", "flac", "opus", "linear16", "mulaw", "alaw"}


def synthesize(
    text,
    language_code,
    speaker,
    *,
    pace=None,
    pitch=None,
    loudness=None,
    speech_sample_rate=None,
    output_audio_codec="wav",
    repeat=1,
):
    model_id = os.environ.get("TTS_MODEL_ID")
    api_key = os.environ.get("SARVAM_API_KEY")
    if not model_id:
        raise RuntimeError("TTS_MODEL_ID is not set.")
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is not set.")
    if not text.strip():
        raise ValueError("Text is empty.")
    count = len(text)
    if count > MAX_CHARS:
        raise ValueError(f"Text has {count} characters. Limit is {MAX_CHARS}.")
    if not language_code or not speaker:
        raise ValueError("language_code and speaker are required.")
    if pace is not None and not 0.5 <= pace <= 2.0:
        raise ValueError("pace must be in 0.5-2.0.")
    if pitch is not None and not -0.5 <= pitch <= 0.5:
        raise ValueError("pitch must be in -0.5 to 0.5.")
    if loudness is not None and not 0.1 <= loudness <= 2.5:
        raise ValueError("loudness must be in 0.1-2.5.")
    if speech_sample_rate is not None and speech_sample_rate not in SAMPLES:
        raise ValueError("Unsupported speech_sample_rate.")
    if output_audio_codec not in CODECS:
        raise ValueError("Unsupported output_audio_codec.")
    if output_audio_codec == "opus" and speech_sample_rate in (None, 22050):
        raise ValueError("opus needs a non-default speech_sample_rate.")

    payload = {
        "model": model_id,
        "text": text,
        "language_code": language_code,
        "speaker": speaker,
    }
    optional = {
        "pace": pace,
        "pitch": pitch,
        "loudness": loudness,
        "speech_sample_rate": speech_sample_rate,
        "output_audio_codec": output_audio_codec,
    }
    for key, value in optional.items():
        if value is not None:
            payload[key] = value

    cached_request = dict(payload)
    cached_request["repeat"] = repeat
    digest = hashlib.sha256(
        json.dumps(cached_request, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    raw_dir = ROOT / "data" / "raw"
    cache_dir = raw_dir / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = cache_dir / f"{digest}.json"

    cached = False
    if cache_path.exists():
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        response = saved["response"]
        latency_ms = saved["latency_ms"]
        cached = True
    else:
        headers = {
            "api-subscription-key": api_key,
            "content-type": "application/json",
        }
        response = None
        latency_ms = None
        for attempt in range(4):
            started = time.perf_counter()
            result = httpx.post(
                API_URL,
                headers=headers,
                json=payload,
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
                f"TTS request failed with HTTP {result.status_code}: {result.text[:500]}"
            )
        stored = {"response": response, "latency_ms": latency_ms}
        stored_text = json.dumps(stored, ensure_ascii=False, indent=2)
        stored_text = stored_text.replace(model_id, "sarvam-latest-tts")
        cache_path.write_text(stored_text, encoding="utf-8")

    audios = response.get("audios") or []
    if not audios:
        raise RuntimeError("Response has no audio.")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    request_id = response.get("request_id") or "no-request-id"
    ext = "wav" if output_audio_codec == "wav" else output_audio_codec
    stem = f"tts_{stamp}_{request_id}_r{repeat}"
    audio_path = raw_dir / f"{stem}.{ext}"
    audio_path.write_bytes(base64.b64decode(audios[0]))

    saved_params = {k: v for k, v in optional.items() if v is not None}
    metadata = {
        "timestamp_utc": stamp,
        "text": text,
        "characters": count,
        "language_code": language_code,
        "speaker": speaker,
        "parameters": saved_params,
        "repeat": repeat,
        "latency_ms": latency_ms,
        "cached": cached,
        "request_id": response.get("request_id"),
        "warnings": response.get("warnings"),
        "warnings_field_present": "warnings" in response,
        "response_fields": sorted(response.keys()),
        "audios_count": len(audios),
        "audio_file": audio_path.name,
    }
    metadata_text = json.dumps(metadata, ensure_ascii=False, indent=2)
    metadata_text = metadata_text.replace(model_id, "sarvam-latest-tts")
    meta_path = raw_dir / f"{stem}.json"
    meta_path.write_text(metadata_text, encoding="utf-8")
    metadata["audio_path"] = str(audio_path)
    metadata["metadata_path"] = str(meta_path)
    return metadata


def main():
    parser = argparse.ArgumentParser(description="Call Sarvam's latest TTS model.")
    parser.add_argument("text")
    parser.add_argument("--lang", default="hi-IN")
    parser.add_argument("--speaker", default=None)
    parser.add_argument("--pace", type=float)
    parser.add_argument("--pitch", type=float)
    parser.add_argument("--loudness", type=float)
    parser.add_argument("--sample-rate", type=int)
    parser.add_argument("--codec", default="wav")
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()

    if args.speaker is None:
        if args.lang == "hi-IN":
            args.speaker = "simran_hi_narration"
        else:
            print("Missing --speaker.")
            return 1
    print(f"Text: {args.text}")
    print(f"Characters: {len(args.text)} / {MAX_CHARS}")
    print(f"Speaker: {args.speaker} ({args.lang})")
    if len(args.text) > MAX_CHARS:
        print("Over the character limit.")
        return 1
    answer = input("Proceed and send this request? Type yes: ").strip().lower()
    if answer != "yes":
        print("Cancelled. No request sent.")
        return 0
    try:
        result = synthesize(
            args.text,
            args.lang,
            args.speaker,
            pace=args.pace,
            pitch=args.pitch,
            loudness=args.loudness,
            speech_sample_rate=args.sample_rate,
            output_audio_codec=args.codec,
            repeat=args.repeat,
        )
    except Exception as exc:
        print(f"Error: {exc}")
        return 1
    print(f"Audio: {result['audio_path']}")
    print(f"Metadata: {result['metadata_path']}")
    print(f"Latency ms: {result['latency_ms']}")
    print(f"Request ID: {result['request_id']}")
    print(f"Warnings: {result['warnings']}")
    print(f"Response fields: {result['response_fields']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
