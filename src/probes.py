"""Probes of undocumented TTS behavior (step 1b).

Groups: repeated identical requests, the 500 limit unit, odd tags,
REST vs streaming status and warnings. Every response is cached by a hash
of the full request and repeat number. All results are observations only.
"""

import argparse
import base64
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT))

from src.stt import transcribe  # noqa: E402

REST_URL = "https://api.sarvam.ai/text-to-speech"
STREAM_URL = "https://api.sarvam.ai/text-to-speech/stream"
LANGUAGE = "hi-IN"
SPEAKER = "simran_hi_narration"
TIMEOUT = 90.0
RAW_DIR = ROOT / "data" / "raw"
CACHE_DIR = RAW_DIR / "cache"

REPEAT_TEXT = "नमस्ते, आज मौसम बहुत अच्छा है।"

LIMIT_A_TEXT = "नमस्ते " * 36
LIMIT_B_TEXT = "का " * 249

TAG_CASES = [
    ("malformed_tag", "<</angry>मुझे यह बिल्कुल पसंद नहीं है।"),
    ("misspelled_emotion", "<hapy>मुझे आज बहुत खुशी है।"),
    ("unsupported_emotion", "<excited>कल हम सब मिलेंगे।"),
    ("stacked_emotions", "<happy><sad>आज का दिन अजीब है।"),
    ("unclosed_tag", "<happy>आज का दिन बहुत सुंदर है।"),
    ("orphan_closing", "यह बात सही है।</sad>"),
    ("tag_inside_word", "ना<happy>मस्ते, कैसे हो?"),
    ("three_sounds", "हाहा [LAUGH] ओह [CRY] [SIGH] अच्छा ठीक है।"),
]
STREAM_CASE = "unsupported_emotion"


def visible_letters(text):
    return sum(1 for ch in text if not unicodedata.combining(ch) and not ch.isspace())


def text_stats(text):
    return {
        "chars": len(text),
        "utf8_bytes": len(text.encode("utf-8")),
        "visible_letters": visible_letters(text),
    }


def clean(text, model_id):
    return text.replace(model_id, "sarvam-latest-tts") if model_id else text


def planned_calls():
    stats = []
    for repeat in (1, 2, 3):
        stats.append(("rest", f"repeat {repeat}", REPEAT_TEXT, repeat))
    stats.append(("rest", "limit A", LIMIT_A_TEXT, 1))
    stats.append(("rest", "limit B (only if A passes)", LIMIT_B_TEXT, 1))
    for name, text in TAG_CASES:
        stats.append(("rest", name, text, 1))
    stats.append(("stream", STREAM_CASE, dict(TAG_CASES)[STREAM_CASE], 1))
    return stats


def env_values():
    model_id = os.environ.get("TTS_MODEL_ID")
    api_key = os.environ.get("SARVAM_API_KEY")
    if not model_id or not api_key:
        raise RuntimeError("TTS_MODEL_ID or SARVAM_API_KEY is not set.")
    return model_id, api_key


def request_with_retries(url, api_key, payload):
    headers = {"api-subscription-key": api_key, "content-type": "application/json"}
    for attempt in range(4):
        started = time.perf_counter()
        result = httpx.post(url, headers=headers, json=payload, timeout=TIMEOUT)
        latency_ms = round((time.perf_counter() - started) * 1000, 1)
        if result.status_code in (429, 503, 504) and attempt < 3:
            raw = result.headers.get("Retry-After")
            try:
                delay = float(raw)
            except (TypeError, ValueError):
                delay = 2.0 ** attempt
            time.sleep(delay)
            continue
        return result, latency_ms
    raise RuntimeError("Retries exhausted.")


def payload_for(text):
    return {
        "model": os.environ.get("TTS_MODEL_ID"),
        "text": text,
        "language_code": LANGUAGE,
        "speaker": SPEAKER,
    }


def cache_key(kind, payload, repeat):
    return hashlib.sha256(
        json.dumps({"kind": kind, "payload": payload, "repeat": repeat}, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def rest_call(label, text, repeat, model_id, api_key):
    payload = payload_for(text)
    cache_path = CACHE_DIR / f"probe_{cache_key('rest', payload, repeat)}.json"
    if cache_path.exists():
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        saved["cached"] = True
        saved["label"] = label
        body = saved.get("response_json")
        error_obj = body.get("error") if isinstance(body, dict) else None
        if not saved.get("error_text"):
            if isinstance(error_obj, dict):
                saved["error_text"] = error_obj.get("message") or json.dumps(error_obj, ensure_ascii=False)
            elif error_obj:
                saved["error_text"] = str(error_obj)
        if not saved.get("request_id") and isinstance(error_obj, dict):
            saved["request_id"] = error_obj.get("request_id") or saved.get("request_id")
            if not saved.get("request_id"):
                saved["request_id"] = (saved.get("response_headers") or {}).get("x-request-id")
        return saved
    result, latency_ms = request_with_retries(REST_URL, api_key, payload)
    try:
        body = result.json()
        parse_ok = True
    except ValueError:
        body = None
        parse_ok = False
    error_obj = body.get("error") if isinstance(body, dict) else None
    error_text = None
    if isinstance(error_obj, dict):
        error_text = error_obj.get("message") or json.dumps(error_obj, ensure_ascii=False)
    elif error_obj:
        error_text = str(error_obj)
    request_id = body.get("request_id") if isinstance(body, dict) else None
    if not request_id and isinstance(error_obj, dict):
        request_id = error_obj.get("request_id")
    stored = {
        "kind": "rest",
        "label": label,
        "text": text,
        "repeat": repeat,
        "status_code": result.status_code,
        "latency_ms": latency_ms,
        "cached": False,
        "request_id": request_id,
        "warnings": body.get("warnings") if isinstance(body, dict) else None,
        "warnings_field_present": isinstance(body, dict) and "warnings" in body,
        "response_fields": sorted(body.keys()) if isinstance(body, dict) else [],
        "response_json": body if parse_ok else None,
        "response_text": None if parse_ok else result.text[:1000],
        "error_text": error_text,
        "response_headers": {
            k.lower(): v for k, v in result.headers.items()
            if k.lower() in ("x-request-id", "x-tts-warnings", "retry-after", "content-type")
        },
    }
    cache_path.write_text(clean(json.dumps(stored, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    return stored


def stream_call(label, text, repeat, model_id, api_key):
    payload = payload_for(text)
    cache_path = CACHE_DIR / f"probe_{cache_key('stream', payload, repeat)}.json"
    if cache_path.exists():
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        saved["cached"] = True
        return saved
    result, latency_ms = request_with_retries(STREAM_URL, api_key, payload)
    audio = result.content
    stored = {
        "kind": "stream",
        "label": label,
        "text": text,
        "repeat": repeat,
        "status_code": result.status_code,
        "latency_ms": latency_ms,
        "cached": False,
        "request_id": (
            result.headers.get("x-request-id")
            or result.headers.get("request-id")
            or result.headers.get("x-sarvam-request-id")
        ),
        "warnings_header": result.headers.get("x-tts-warnings"),
        "response_headers": {
            k.lower(): v for k, v in result.headers.items()
            if k.lower().startswith("x-") or k.lower() in ("content-type", "retry-after")
        },
        "audio_b64": base64.b64encode(audio).decode("ascii") if result.status_code == 200 else None,
        "audio_bytes": len(audio),
        "response_text": None if result.status_code == 200 else result.text[:1000],
    }
    cache_path.write_text(clean(json.dumps(stored, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    return stored


def save_rest_audio(stored, label, stamp):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None, None, None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    safe = re.sub(r"[^a-z0-9_]+", "_", label.lower())
    path = RAW_DIR / f"probe_{stamp}_{safe}_{rid}_r{stored['repeat']}.wav"
    path.write_bytes(data)
    return path, hashlib.sha256(data).hexdigest(), len(data)


def save_stream_audio(stored, label, stamp):
    if stored.get("status_code") != 200 or not stored.get("audio_b64"):
        return None, None, None
    data = base64.b64decode(stored["audio_b64"])
    rid = stored.get("request_id") or "no-id"
    safe = re.sub(r"[^a-z0-9_]+", "_", label.lower())
    path = RAW_DIR / f"probe_{stamp}_{safe}_stream_{rid}_r{stored['repeat']}.mp3"
    path.write_bytes(data)
    return path, hashlib.sha256(data).hexdigest(), len(data)


def run_stt(audio_path):
    if not audio_path:
        return None
    try:
        result = transcribe(audio_path, LANGUAGE, "transcribe", 1)
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}
    return {
        "transcript": result.get("transcript"),
        "language_code": result.get("language_code"),
        "request_id": result.get("request_id"),
        "output_path": Path(result["output_path"]).name,
        "latency_ms": result.get("latency_ms"),
    }


def print_plan():
    model_id, _ = env_values()
    rest_stats = []
    for repeat in (1, 2, 3):
        rest_stats.append(("rest", f"repeat {repeat}", REPEAT_TEXT, repeat))
    rest_stats.append(("rest", "limit A", LIMIT_A_TEXT, 1))
    rest_stats.append(("rest", "limit B (only if A passes)", LIMIT_B_TEXT, 1))
    for name, text in TAG_CASES:
        rest_stats.append(("rest", name, text, 1))
    rest_stats.append(("stream", STREAM_CASE, dict(TAG_CASES)[STREAM_CASE], 1))

    print(f"Speaker: {SPEAKER} ({LANGUAGE})")
    print("Planned requests:")
    total_chars = 0
    max_rest = 0
    for kind, label, text, repeat in rest_stats:
        stats = text_stats(text)
        total_chars += stats["chars"]
        if kind == "rest":
            max_rest += 1
        print(
            f"  {kind:6} {label:28} repeat={repeat} "
            f"chars={stats['chars']} bytes={stats['utf8_bytes']} visible={stats['visible_letters']}"
        )
    print(
        f"TTS: up to {max_rest} REST calls + 1 stream call = {max_rest + 1} calls. "
        f"If limit A returns 400, limit B is skipped: {max_rest - 1} REST + 1 stream = {max_rest} calls."
    )
    print(f"TTS total input characters sent: up to {total_chars} (limit B adds {len(LIMIT_B_TEXT)} only if limit A passes).")
    print(f"Saaras: up to {len(TAG_CASES)} calls (one per tag case that returns 200 audio, under 30 s each).")
    print(f"Total calls: up to {max_rest + 1 + len(TAG_CASES)}, at least {max_rest + len(TAG_CASES)}.")


def write_probes_md(run):
    stamp = run["timestamp_utc"]
    model_id, _ = env_values()
    lines = [
        "# Probes: undocumented TTS behavior",
        "",
        f"Run (UTC): {stamp}. Model: sarvam-latest-tts. Speaker: {SPEAKER}. Language: {LANGUAGE}.",
        "These are observations only. No item is called a bug until confirmed by ear.",
        "",
        "## 1. Three identical requests",
        "",
        f"Text: `{REPEAT_TEXT}` ({text_stats(REPEAT_TEXT)['chars']} chars). Same payload, repeat numbers 1, 2, 3 bypass the cache.",
        "",
        "| repeat | status | request_id | warnings | audio bytes | audio sha256 |",
        "|---|---|---|---|---|---|",
    ]
    repeat_rows = run["repeat"]
    for row in repeat_rows:
        lines.append(
            f"| {row['repeat']} | {row['status_code']} | {row.get('request_id')} | "
            f"`{json.dumps(row.get('warnings'), ensure_ascii=False)}` | {row.get('audio_bytes')} | "
            f"`{row.get('audio_sha256')}` |"
        )
    hashes = [row.get("audio_sha256") for row in repeat_rows if row.get("status_code") == 200]
    if len(hashes) == 3:
        lines.append("")
        lines.append(f"Identical audio bytes across all 3 calls: {'yes' if len(set(hashes)) == 1 else 'no'}.")
    else:
        lines.append("")
        lines.append("Not all 3 calls returned 200 audio. Compare only the rows with audio.")
    lines += ["", "Audio files:", ""]
    for row in repeat_rows:
        if row.get("audio_file"):
            lines.append(f"- repeat {row['repeat']}: `data/raw/{row['audio_file']}`")

    lines += ["", "## 2. What does the 500 limit count?", "",
              "Definition used for visible letters: Unicode base characters, excluding combining marks and spaces.", ""]
    for row in run["limit"]:
        stats = row["stats"]
        lines += [
            f"### {row['label']}",
            "",
            f"Text construction: {row['construction']}.",
            f"Characters (code points): {stats['chars']}. UTF-8 bytes: {stats['utf8_bytes']}. Visible letters: {stats['visible_letters']}.",
            f"Status: {row['status_code']}. Request ID: {row.get('request_id')}.",
            f"Warnings: `{json.dumps(row.get('warnings'), ensure_ascii=False)}`.",
            f"Response fields: {row.get('response_fields')}.",
        ]
        if row.get("response_text"):
            lines.append(f"Error body: `{str(row['response_text'])[:300]}`")
        if row.get("error_text"):
            lines.append(f"Error message: `{row['error_text']}`")
        if row.get("audio_file") and row["label"].startswith("limit"):
            lines.append(f"Audio file: `data/raw/{row['audio_file']}`")
        lines.append("")

    lines += ["## 3. Tag probes", "",
              "Each case is one REST call, then one Saaras transcription when audio returns.", ""]
    for row in run["tags"]:
        stats = text_stats(row["text"])
        lines += [
            f"### {row['label']}",
            "",
            f"Text: `{row['text']}`",
            f"Counts: chars {stats['chars']}, UTF-8 bytes {stats['utf8_bytes']}, visible letters {stats['visible_letters']}.",
            f"Status: {row['status_code']}. Request ID: {row.get('request_id')}.",
            f"Warnings: `{json.dumps(row.get('warnings'), ensure_ascii=False)}`.",
        ]
        if row.get("response_text"):
            lines.append(f"Error body: `{str(row['response_text'])[:300]}`")
        if row.get("error_text"):
            lines.append(f"Error message: `{row['error_text']}`")
        if row.get("audio_file"):
            lines.append(f"Audio: `data/raw/{row['audio_file']}` ({row.get('audio_bytes')} bytes, sha256 `{row.get('audio_sha256')}`).")
        stt = row.get("stt")
        if stt is None:
            lines.append("Saaras: not called (no audio).")
        elif "error" in stt:
            lines.append(f"Saaras error: `{stt['error']}`")
        else:
            lines.append(
                f"Saaras transcript: `{stt.get('transcript')}` (lang {stt.get('language_code')}, "
                f"request_id {stt.get('request_id')}, file `data/raw/{stt.get('output_path')}`)."
            )
        lines.append("")

    lines += ["## 4. REST vs streaming for the same input", "",
              f"Text: `{dict(TAG_CASES)[STREAM_CASE]}`. Same JSON body sent to both endpoints (default codecs).", ""]
    r = run["stream_compare"]["rest"]
    s = run["stream_compare"]["stream"]
    lines += [
        f"- REST: status {r['status_code']}, warnings `{json.dumps(r.get('warnings'), ensure_ascii=False)}`, request_id {r.get('request_id')}, fields {r.get('response_fields')}.",
        f"- Stream: status {s['status_code']}, x-tts-warnings header `{s.get('warnings_header')}`, request_id {s.get('request_id')}, headers {s.get('response_headers')}.",
    ]
    if s.get("response_text"):
        lines.append(f"- Stream error body: `{str(s['response_text'])[:300]}`.")
    if s.get("audio_file"):
        lines.append(f"- Stream audio: `data/raw/{s['audio_file']}` ({s.get('audio_bytes')} bytes).")
    lines.append("")

    lines += ["## Open questions", "",
              "- Audio content was not listened to. Tag effects and quality are unverified.",
              "- A 400 response is documented for bad input. A 200 response with a warning is recorded as is.",
              ""]
    out = clean("\n".join(lines), model_id)
    (ROOT / "PROBES.md").write_text(out, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Run undocumented-behavior TTS probes.")
    parser.add_argument("--yes", action="store_true", help="Skip the confirmation prompt.")
    args = parser.parse_args()

    print_plan()
    if not args.yes:
        answer = input("Proceed and send these requests? Type yes: ").strip().lower()
        if answer != "yes":
            print("Cancelled. No requests sent.")
            return 0

    model_id, api_key = env_values()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run = {"timestamp_utc": stamp, "repeat": [], "limit": [], "tags": []}

    # 1. Three identical requests, repeat 1, 2, 3.
    print("\n== 1. Three identical requests ==")
    for repeat in (1, 2, 3):
        stored = rest_call(f"repeat_{repeat}", REPEAT_TEXT, repeat, model_id, api_key)
        path, sha, size = save_rest_audio(stored, f"repeat_{repeat}", stamp)
        row = {
            "repeat": repeat,
            "status_code": stored["status_code"],
            "request_id": stored.get("request_id"),
            "warnings": stored.get("warnings"),
            "cached": stored.get("cached"),
            "audio_file": path.name if path else None,
            "audio_sha256": sha,
            "audio_bytes": size,
        }
        run["repeat"].append(row)
        print(f"repeat {repeat}: status {row['status_code']} request_id {row['request_id']} warnings {row['warnings']} sha256 {sha} bytes {len_ok(row)}")
    hashes = [r["audio_sha256"] for r in run["repeat"] if r["status_code"] == 200 and r["audio_sha256"]]
    print(f"identical audio bytes: {'yes' if len(hashes) == 3 and len(set(hashes)) == 1 else 'no or incomplete'}")

    # 2. Limit unit: A separates bytes; B separates code points from visible letters.
    print("\n== 2. 500 limit unit ==")
    limit_specs = [
        ("limit_a", "36 repeats of the word namaste plus a space", LIMIT_A_TEXT),
        ("limit_b", "249 repeats of the word kaa plus a space (only if limit A passes)", LIMIT_B_TEXT),
    ]
    limit_a_passed = False
    for label, construction, text in limit_specs:
        if label == "limit_b" and not limit_a_passed:
            print("limit B skipped: limit A returned non-200, so the limit rejects a request under 500 characters and 500 visible letters.")
            run["limit"].append({
                "label": label,
                "construction": construction,
                "stats": text_stats(text),
                "status_code": "skipped",
                "request_id": None,
                "warnings": None,
                "response_fields": [],
                "response_text": "Skipped because limit A returned non-200.",
            })
            continue
        stored = rest_call(label, text, 1, model_id, api_key)
        path, sha, size = save_rest_audio(stored, label, stamp)
        row = {
            "label": label,
            "construction": construction,
            "text": text,
            "stats": text_stats(text),
            "status_code": stored["status_code"],
            "request_id": stored.get("request_id"),
            "warnings": stored.get("warnings"),
            "response_fields": stored.get("response_fields"),
            "response_text": stored.get("response_text"),
            "error_text": stored.get("error_text"),
            "audio_file": path.name if path else None,
            "audio_sha256": sha,
            "audio_bytes": size,
            "cached": stored.get("cached"),
        }
        run["limit"].append(row)
        print(
            f"{label}: chars={row['stats']['chars']} bytes={row['stats']['utf8_bytes']} "
            f"visible={row['stats']['visible_letters']} status={row['status_code']} "
            f"request_id={row['request_id']} warnings={row['warnings']} error={row.get('error_text') or row.get('response_text')}"
        )
        if stored["status_code"] == 200:
            limit_a_passed = True

    # 3. Tag probes.
    print("\n== 3. Tag probes ==")
    rest_cache = {}
    for name, text in TAG_CASES:
        stored = rest_call(name, text, 1, model_id, api_key)
        rest_cache[name] = stored
        path, sha, size = save_rest_audio(stored, name, stamp)
        stt = run_stt(path)
        row = {
            "label": name,
            "text": text,
            "status_code": stored["status_code"],
            "request_id": stored.get("request_id"),
            "warnings": stored.get("warnings"),
            "response_fields": stored.get("response_fields"),
            "response_text": stored.get("response_text"),
            "error_text": stored.get("error_text"),
            "audio_file": path.name if path else None,
            "audio_sha256": sha,
            "audio_bytes": size,
            "stt": stt,
        }
        run["tags"].append(row)
        transcript = stt.get("transcript") if isinstance(stt, dict) and "transcript" in stt else stt
        print(
            f"{name}: status={row['status_code']} request_id={row['request_id']} warnings={row['warnings']} "
            f"audio={row['audio_file']} stt={transcript} error={row.get('error_text') or row.get('response_text')}"
        )

    # 4. Streaming vs REST for the same input.
    print("\n== 4. REST vs streaming ==")
    stream_text = dict(TAG_CASES)[STREAM_CASE]
    rest_row = rest_cache[STREAM_CASE]
    stream_stored = stream_call(STREAM_CASE, stream_text, 1, model_id, api_key)
    s_path, s_sha, s_size = save_stream_audio(stream_stored, STREAM_CASE, stamp)
    stream_row = {
        "status_code": stream_stored["status_code"],
        "request_id": stream_stored.get("request_id"),
        "warnings_header": stream_stored.get("warnings_header"),
        "response_headers": stream_stored.get("response_headers"),
        "response_text": stream_stored.get("response_text"),
        "audio_file": s_path.name if s_path else None,
        "audio_sha256": s_sha,
        "audio_bytes": s_size,
        "latency_ms": stream_stored.get("latency_ms"),
        "cached": stream_stored.get("cached"),
    }
    run["stream_compare"] = {
        "rest": {
            "status_code": rest_row["status_code"],
            "warnings": rest_row.get("warnings"),
            "request_id": rest_row.get("request_id"),
            "response_fields": rest_row.get("response_fields"),
        },
        "stream": stream_row,
    }
    print(
        f"REST: status={rest_row['status_code']} warnings={rest_row.get('warnings')} request_id={rest_row.get('request_id')}"
    )
    print(
        f"Stream: status={stream_row['status_code']} warnings_header={stream_row['warnings_header']} "
        f"request_id={stream_row['request_id']} headers={stream_row['response_headers']} audio={stream_row['audio_file']}"
    )
    if stream_row["response_text"]:
        print(f"Stream body: {stream_row['response_text']}")

    raw_run_path = RAW_DIR / f"probes_run_{stamp}.json"
    raw_run_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    write_probes_md(run)
    print(f"\nRun data: {raw_run_path}")
    print(f"Observations saved to {ROOT / 'PROBES.md'}")
    return 0


def len_ok(row):
    return row.get("audio_bytes")


if __name__ == "__main__":
    sys.exit(main())
