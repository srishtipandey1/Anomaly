"""Measure stray bracket prefixes before a Hindi sentence (suspect report).

Runs each prefix 5 times, transcribes every clip with Saaras, then runs the
shortest triggering prefix 20 times in total. Uses the probe cache scheme
(rest payload + repeat) so an earlier identical request is reused.
Observations only. Nothing is called a bug until the user listens.
"""

import argparse
import base64
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT))

from src.stt import transcribe  # noqa: E402

REST_URL = "https://api.sarvam.ai/text-to-speech"
LANGUAGE = "hi-IN"
SPEAKER = "simran_hi_narration"
SENTENCE = "मुझे यह बिल्कुल पसंद नहीं है।"
PREFIXES = ["<</angry>", "<</angry>>", "<<angry>", "<angry>>", "<", "</angry>"]
CONTROL = ""
FIRST_ROUND = 5
TOTAL_RUNS = 20
TIMEOUT = 90.0
RAW_DIR = ROOT / "data" / "raw"
CACHE_DIR = RAW_DIR / "cache"
FINDINGS = ROOT / "findings" / "stray_bracket.md"

KNOWN_WORDS = {"मुझे", "यह", "ये", "बिल्कुल", "पसंद", "नहीं", "है"}
SENTENCE_WORDS = {"मुझे", "यह", "बिल्कुल", "पसंद", "नहीं", "है"}


def normalize_tokens(text):
    text = re.sub(r"[।,.?!;:\"'()\[\]<>/]", " ", text or "")
    return [tok for tok in text.split() if tok]


def leading_extra(transcript):
    """Words at the start of the transcript that are not the sentence."""
    tokens = normalize_tokens(transcript)
    for i, tok in enumerate(tokens):
        if tok in KNOWN_WORDS:
            return tokens[:i]
    return tokens


def text_of(prefix):
    return prefix + SENTENCE


def env_values():
    model_id = os.environ.get("TTS_MODEL_ID")
    api_key = os.environ.get("SARVAM_API_KEY")
    if not model_id or not api_key:
        raise RuntimeError("TTS_MODEL_ID or SARVAM_API_KEY is not set.")
    return model_id, api_key


def clean(text, model_id):
    return text.replace(model_id, "sarvam-latest-tts") if model_id else text


def payload_for(text):
    return {
        "model": os.environ.get("TTS_MODEL_ID"),
        "text": text,
        "language_code": LANGUAGE,
        "speaker": SPEAKER,
    }


def cache_key(payload, repeat):
    return hashlib.sha256(
        json.dumps({"kind": "rest", "payload": payload, "repeat": repeat},
                   sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def request_with_retries(api_key, payload):
    headers = {"api-subscription-key": api_key, "content-type": "application/json"}
    for attempt in range(4):
        started = time.perf_counter()
        result = httpx.post(REST_URL, headers=headers, json=payload, timeout=TIMEOUT)
        latency_ms = round((time.perf_counter() - started) * 1000, 1)
        if result.status_code in (429, 503, 504) and attempt < 3:
            try:
                delay = float(result.headers.get("Retry-After"))
            except (TypeError, ValueError):
                delay = 2.0 ** attempt
            time.sleep(delay)
            continue
        return result, latency_ms
    raise RuntimeError("Retries exhausted.")


def rest_call(label, text, repeat, model_id, api_key):
    payload = payload_for(text)
    cache_path = CACHE_DIR / f"probe_{cache_key(payload, repeat)}.json"
    if cache_path.exists():
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        saved["cached"] = True
        saved["label"] = label
        return saved
    result, latency_ms = request_with_retries(api_key, payload)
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
    cache_path.write_text(clean(json.dumps(stored, ensure_ascii=False, indent=2), model_id),
                          encoding="utf-8")
    return stored


def save_audio(stored, label, repeat, stamp):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    safe = re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")
    path = RAW_DIR / f"stray_{stamp}_{safe}_{rid}_r{repeat}.wav"
    path.write_bytes(data)
    return path


def measure_clip(label, text, repeat, stamp, model_id, api_key):
    stored = rest_call(label, text, repeat, model_id, api_key)
    path = save_audio(stored, label, repeat, stamp)
    stt = None
    if path:
        try:
            res = transcribe(path, LANGUAGE, "transcribe", 1)
            stt = {
                "transcript": res.get("transcript"),
                "language_code": res.get("language_code"),
                "request_id": res.get("request_id"),
                "output_path": Path(res["output_path"]).name,
                "cached": res.get("cached"),
            }
        except Exception as exc:  # noqa: BLE001
            stt = {"error": str(exc)}
    transcript = stt.get("transcript") if stt and "transcript" in stt else None
    extra = leading_extra(transcript) if transcript is not None else []
    return {
        "label": label,
        "prefix": label,
        "repeat": repeat,
        "chars": len(text),
        "status_code": stored.get("status_code"),
        "request_id": stored.get("request_id"),
        "warnings": stored.get("warnings"),
        "warnings_present": stored.get("warnings") is not None,
        "error": stored.get("error_text") or stored.get("response_text"),
        "tts_cached": stored.get("cached"),
        "audio_file": path.name if path else None,
        "stt": stt,
        "transcript": transcript,
        "extra_words": extra,
        "begins_with_extra": len(extra) > 0,
    }


def plan_text():
    model_id, _ = env_values()
    lines = [f"Speaker: {SPEAKER} ({LANGUAGE})", f"Sentence: {SENTENCE} ({len(SENTENCE)} chars)"]
    conditions = [(p if p else "(control) no prefix", text_of(p)) for p in PREFIXES + [CONTROL]]
    total_chars = 0
    for name, text in conditions:
        total_chars += len(text) * FIRST_ROUND
        lines.append(f"  {name:16} chars={len(text):2}  x{FIRST_ROUND} repeats  (text: {text})")
    tts_calls = len(conditions) * FIRST_ROUND
    stt_calls = tts_calls
    lines.append(f"Round 1: {tts_calls} TTS calls + {stt_calls} Saaras calls, {total_chars} TTS input chars.")
    min_extra = min(PREFIXES, key=len)
    worst_chars = total_chars + len(text_of(min_extra)) * (TOTAL_RUNS - FIRST_ROUND)
    lines.append(
        f"Round 2 (only if a prefix triggers): shortest triggering prefix to {TOTAL_RUNS} runs total = "
        f"up to {TOTAL_RUNS - FIRST_ROUND} more TTS + {TOTAL_RUNS - FIRST_ROUND} more Saaras calls, "
        f"up to {len(text_of(min_extra)) * (TOTAL_RUNS - FIRST_ROUND)} more chars."
    )
    lines.append(
        f"Worst case total: {tts_calls + TOTAL_RUNS - FIRST_ROUND} TTS calls + "
        f"{stt_calls + TOTAL_RUNS - FIRST_ROUND} Saaras calls, {worst_chars} TTS input chars. "
        "Cache hits may lower the count."
    )
    lines.append("Estimated cost is small; see README for limits.")
    return "\n".join(lines)


def summarize(rows):
    n = len(rows)
    hits = sum(1 for r in rows if r["begins_with_extra"])
    ok = sum(1 for r in rows if r["status_code"] == 200 and r["transcript"] is not None)
    return n, hits, ok


def write_findings(run, model_id):
    stamp = run["timestamp_utc"]
    lines = [
        "# Stray bracket prefix: spoken extra words (suspect)",
        "",
        f"Run (UTC): {stamp}. Model: sarvam-latest-tts. Speaker: {SPEAKER}. Language: {LANGUAGE}.",
        f"Sentence: `{SENTENCE}` ({len(SENTENCE)} chars). Test input is `prefix + sentence`.",
        "",
        "Status: SUSPECT. The user has not confirmed this by ear yet. Do not call it a bug until then.",
        "",
        "## User listening note",
        "",
        "- From PROBES.md, the user listened to the `<</angry>...` clip and heard \"less than\" at the start.",
        "",
        "## Method",
        "",
        "- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call.",
        "- Detector: words at the start of the transcript before the first known sentence word.",
        "  A clip counts as triggering when at least one such extra word is present.",
        "- Every clip is cached by the full request and repeat number. Earlier probes may be reused.",
        "",
        "## Round 1: prefixes, 5 repeats each",
        "",
    ]
    for cond in run["round1"]:
        name = cond["prefix"] if cond["prefix"] else "(control) no prefix"
        rows = cond["rows"]
        n, hits, ok = summarize(rows)
        warnings = sorted({json.dumps(r["warnings"], ensure_ascii=False) for r in rows})
        lines += [
            f"### {name}",
            "",
            f"Extra leading words: {hits} of {n} clips ({ok} clips transcribed).",
            f"Warnings seen: {', '.join(f'`{w}`' for w in warnings)}.",
            "",
            "| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |",
            "|---|---|---|---|---|---|---|",
        ]
        for r in rows:
            if r["status_code"] != 200:
                lines.append(f"| {r['repeat']} | {r['request_id']} | {json.dumps(r['warnings'], ensure_ascii=False)} | HTTP {r['status_code']}: {r['error']} | - | - | - |")
                continue
            stt = r.get("stt") or {}
            stt_id = stt.get("request_id") or ("error: " + stt["error"] if "error" in stt else "-")
            extra = " ".join(r["extra_words"]) if r["extra_words"] else "(none)"
            lines.append(
                f"| {r['repeat']} | {r['request_id']} | `{json.dumps(r['warnings'], ensure_ascii=False)}` | "
                f"`{r['transcript']}` | {extra} | {stt_id} | `data/raw/{r['audio_file']}` |"
            )
        lines.append("")

    trigger = run.get("trigger_prefix")
    lines += ["## Shortest triggering prefix", ""]
    if trigger is None:
        lines += ["No prefix triggered extra leading words in round 1. Round 2 was not run.", ""]
    else:
        lines += [
            f"Chosen prefix: `{trigger}` ({len(trigger)} chars). Order: shortest length, then most triggers in round 1.",
            "",
            f"## Round 2: `{trigger}` run {TOTAL_RUNS} times in total",
            "",
            "Repeats 1-5 are from round 1. Repeats 6-20 are new calls.",
            "",
        ]
        rows = run["round2"]
        n, hits, ok = summarize(rows)
        warnings = sorted({json.dumps(r["warnings"], ensure_ascii=False) for r in rows})
        lines += [
            f"Extra leading words: {hits} of {n} clips ({ok} clips transcribed).",
            f"Warnings seen: {', '.join(f'`{w}`' for w in warnings)}.",
            "",
            "| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |",
            "|---|---|---|---|---|---|---|",
        ]
        for r in rows:
            stt = r.get("stt") or {}
            stt_id = stt.get("request_id") or ("error: " + stt["error"] if "error" in stt else "-")
            extra = " ".join(r["extra_words"]) if r["extra_words"] else "(none)"
            lines.append(
                f"| {r['repeat']} | {r['request_id']} | `{json.dumps(r['warnings'], ensure_ascii=False)}` | "
                f"`{r['transcript']}` | {extra} | {stt_id} | `data/raw/{r['audio_file']}` |"
            )
        lines.append("")
        extra_texts = sorted({" ".join(r["extra_words"]) for r in rows if r["extra_words"]})
        lines += ["Extra leading word strings seen: " + (", ".join(f"`{t}`" for t in extra_texts) if extra_texts else "none") + ".", ""]

    lines += [
        "## Open questions",
        "",
        "- The user has not listened to any clip from this run. It stays a suspect until the user confirms by ear.",
        "- Status codes, warnings and transcripts are from real responses; audio files are in `data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Measure stray bracket prefix suspect.")
    parser.add_argument("--plan", action="store_true", help="Print the plan and exit.")
    parser.add_argument("--yes", action="store_true", help="Skip the confirmation prompt.")
    args = parser.parse_args()

    print(plan_text())
    if args.plan:
        return 0
    if not args.yes:
        answer = input("Proceed and send these requests? Type yes: ").strip().lower()
        if answer != "yes":
            print("Cancelled. No requests sent.")
            return 0

    model_id, api_key = env_values()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run = {"timestamp_utc": stamp, "round1": [], "trigger_prefix": None, "round2": []}

    print("\n== Round 1 ==")
    for prefix in PREFIXES + [CONTROL]:
        label = prefix if prefix else "control"
        text = text_of(prefix)
        rows = []
        for repeat in range(1, FIRST_ROUND + 1):
            row = measure_clip(label, text, repeat, stamp, model_id, api_key)
            rows.append(row)
            print(
                f"{label!r} r{repeat}: status={row['status_code']} tts_id={row['request_id']} "
                f"warnings={row['warnings']} extra={row['extra_words']} transcript={row['transcript']}"
            )
        run["round1"].append({"prefix": prefix, "label": label, "rows": rows})

    candidates = []
    for cond in run["round1"]:
        if not cond["prefix"]:
            continue
        hits = sum(1 for r in cond["rows"] if r["begins_with_extra"])
        if hits > 0:
            candidates.append((len(cond["prefix"]), -hits, cond["prefix"], hits, cond["rows"]))
    if candidates:
        candidates.sort(key=lambda c: (c[0], c[1]))
        trigger = candidates[0][2]
        run["trigger_prefix"] = trigger
        base_rows = candidates[0][4]
        rows = list(base_rows)
        print(f"\nShortest triggering prefix: {trigger!r} ({len(trigger)} chars). Round 2, repeats 6-{TOTAL_RUNS} ==")
        for repeat in range(FIRST_ROUND + 1, TOTAL_RUNS + 1):
            row = measure_clip(trigger, text_of(trigger), repeat, stamp, model_id, api_key)
            rows.append(row)
            print(
                f"{trigger!r} r{repeat}: status={row['status_code']} tts_id={row['request_id']} "
                f"warnings={row['warnings']} extra={row['extra_words']} transcript={row['transcript']}"
            )
        run["round2"] = rows
    else:
        print("\nNo prefix triggered extra leading words. Round 2 skipped.")

    raw_path = RAW_DIR / f"stray_bracket_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    write_findings(run, model_id)
    print(f"\nRun data: {raw_path}")
    print(f"Findings saved to {FINDINGS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
