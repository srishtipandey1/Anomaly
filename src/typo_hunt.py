"""Hunt tag typos: malformed tags spoken aloud (suspect report).

Runs each tag prefix 5 times before one fixed Hindi sentence, transcribes
every clip with Saaras, and flags any word in the transcript that is not
part of the sentence, at any position. Uses the probe cache scheme
(rest payload + repeat) so an earlier identical request is reused.
Observations only. Nothing is called a bug until confirmed by ear.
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
REPEATS = 5
TIMEOUT = 90.0
HARD_MAX_TTS_CALLS = 80
HARD_MAX_CHARS = 4000

CONDITIONS = [
    {"prefix": "<happy>", "label": "tag_control_happy", "note": "control: valid emotion tag"},
    {"prefix": "<happy", "label": "tag_open_happy", "note": "missing closing >"},
    {"prefix": "happy>", "label": "tag_close_happy", "note": "missing opening <"},
    {"prefix": "<<happy>", "label": "tag_double_open", "note": "extra <"},
    {"prefix": "<happy>>", "label": "tag_double_close", "note": "extra >"},
    {"prefix": "< happy>", "label": "tag_space_open", "note": "space after <"},
    {"prefix": "<happy >", "label": "tag_space_close", "note": "space before >"},
    {"prefix": "<happy/>", "label": "tag_self_close", "note": "self-closing tag"},
    {"prefix": "[LAUGH]", "label": "sound_control_laugh", "note": "control: valid sound tag"},
    {"prefix": "[LAUGH", "label": "sound_open_laugh", "note": "missing closing ]"},
    {"prefix": "LAUGH]", "label": "sound_close_laugh", "note": "missing opening ["},
    {"prefix": "[[LAUGH]]", "label": "sound_double_laugh", "note": "extra brackets"},
    {"prefix": "", "label": "no_prefix", "note": "control: no prefix"},
]

# User listening checks for repeat 1 of each flagged prefix: (prefix, repeat) -> (file, what was heard).
CONFIRMED_BY_EAR = {
    ("<happy", 1): ("data/raw/listen/typos/1_unclosed.wav", 'clearly says "less than"'),
    ("happy>", 1): ("data/raw/listen/typos/2_no_open.wav", 'clearly says "greater than"'),
    ("<<happy>", 1): ("data/raw/listen/typos/3_double_open.wav", 'clearly says "less than"'),
    ("<happy>>", 1): ("data/raw/listen/typos/4_double_close.wav", 'clearly says "greater than"'),
    ("<happy/>", 1): ("data/raw/listen/typos/5_slash.wav", 'clearly says "less than" and "greater than"'),
}

# Transcript spelling variants that count as the same sentence word.
VARIANTS = {"ये": "यह", "बिलकुल": "बिल्कुल"}

RAW_DIR = ROOT / "data" / "raw"
CACHE_DIR = RAW_DIR / "cache"
FINDINGS = ROOT / "findings" / "typos.md"


def normalize_tokens(text):
    text = re.sub(r"[।,.?!;:\"'()\[\]<>/]", " ", text or "")
    tokens = [VARIANTS.get(tok.lower(), tok.lower()) for tok in text.split() if tok]
    return tokens


def analyze(transcript):
    """Match sentence words in order; flag every other transcript word anywhere."""
    expected = normalize_tokens(SENTENCE)
    got = normalize_tokens(transcript)
    used = [False] * len(got)
    j = 0
    for i, tok in enumerate(got):
        if j < len(expected) and tok == expected[j]:
            used[i] = True
            j += 1
    added = [{"word": tok, "position": i + 1} for i, tok in enumerate(got) if not used[i]]
    return {
        "tokens": got,
        "added": added,
        "added_words": [a["word"] for a in added],
        "missing": expected[j:],
        "sentence_words_matched": j,
    }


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


def save_audio(stored, index, label, repeat, stamp):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    path = RAW_DIR / f"typo_{stamp}_{index:02d}_{label}_{rid}_r{repeat}.wav"
    path.write_bytes(data)
    return path


def measure_clip(index, cond, repeat, stamp, model_id, api_key):
    text = text_of(cond["prefix"])
    stored = rest_call(cond["label"], text, repeat, model_id, api_key)
    path = save_audio(stored, index, cond["label"], repeat, stamp)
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
    analysis = analyze(transcript) if transcript is not None else None
    return {
        "label": cond["label"],
        "prefix": cond["prefix"],
        "note": cond["note"],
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
        "added": analysis["added"] if analysis else [],
        "added_words": analysis["added_words"] if analysis else [],
        "missing": analysis["missing"] if analysis else [],
        "sentence_words_matched": analysis["sentence_words_matched"] if analysis else 0,
        "flagged": bool(analysis and analysis["added"]),
    }


def plan_text():
    model_id, _ = env_values()
    payloads = {c["label"]: payload_for(text_of(c["prefix"])) for c in CONDITIONS}
    total_calls = len(CONDITIONS) * REPEATS
    total_chars = sum(len(text_of(c["prefix"])) * REPEATS for c in CONDITIONS)
    cached = 0
    for cond in CONDITIONS:
        for repeat in range(1, REPEATS + 1):
            key = cache_key(payloads[cond["label"]], repeat)
            if (CACHE_DIR / f"probe_{key}.json").exists():
                cached += 1
    new_calls = total_calls - cached
    lines = [
        f"Speaker: {SPEAKER} ({LANGUAGE})",
        f"Sentence: {SENTENCE} ({len(SENTENCE)} chars)",
        f"Repeats per condition: {REPEATS}",
        "",
    ]
    for cond in CONDITIONS:
        name = f"`{cond['prefix']}`" if cond["prefix"] else "(no prefix)"
        lines.append(
            f"  {name:14} {cond['note']:30} chars={len(text_of(cond['prefix'])):2}  "
            f"x{REPEATS} repeats"
        )
    lines += [
        "",
        f"Plan: {total_calls} TTS calls + up to {total_calls} Saaras calls, {total_chars} TTS input chars.",
        f"Cache: {cached} TTS call(s) already cached, so up to {new_calls} new TTS calls + {new_calls} new Saaras calls.",
        f"Hard limit: {HARD_MAX_TTS_CALLS} TTS calls and {HARD_MAX_CHARS} TTS input chars; this plan is under both.",
        "Cost estimate: small; see README for limits.",
    ]
    if total_calls > HARD_MAX_TTS_CALLS or total_chars > HARD_MAX_CHARS:
        raise RuntimeError("Plan is over the hard limit.")
    return "\n".join(lines)


def summarize(rows):
    n = len(rows)
    flagged = sum(1 for r in rows if r["flagged"])
    missing = sum(1 for r in rows if r["missing"])
    ok = sum(1 for r in rows if r["status_code"] == 200 and r["transcript"] is not None)
    return n, flagged, missing, ok


def added_text(row):
    if not row["added"]:
        return "(none)"
    return ", ".join(f"{a['word']} (token {a['position']})" for a in row["added"])


def write_findings(run, model_id):
    # Recompute from transcripts so the findings always match the current detector.
    for cond in run["conditions"]:
        for row in cond["rows"]:
            if row.get("transcript") is not None:
                a = analyze(row["transcript"])
                row["added"] = a["added"]
                row["added_words"] = a["added_words"]
                row["missing"] = a["missing"]
                row["sentence_words_matched"] = a["sentence_words_matched"]
                row["flagged"] = bool(a["added"])
    stamp = run["timestamp_utc"]
    lines = [
        "# Tag typo hunt: spoken extra words (suspect)",
        "",
        f"Run (UTC): {stamp}. Model: sarvam-latest-tts. Speaker: {SPEAKER}. Language: {LANGUAGE}.",
        f"Sentence: `{SENTENCE}` ({len(SENTENCE)} chars). Test input is `prefix + sentence`.",
        f"Repeats per condition: {REPEATS}.",
        "",
        "Status: SUSPECT for all clips except the five repeat-1 clips confirmed by ear "
        "(`<happy`, `happy>`, `<<happy>`, `<happy>>`, `<happy/>`). Confirmed by ear for those five clips only. "
        "Do not call the other clips a bug until then.",
        "",
        "## User listening note",
        "",
        "- The user listened to the five clips in `data/raw/listen/typos/` (repeat 1 of each flagged prefix). "
        "Every clip clearly says \"less than\", \"greater than\" or both:",
        "- `<happy` repeat 1 (`1_unclosed.wav`): clearly says \"less than\".",
        "- `happy>` repeat 1 (`2_no_open.wav`): clearly says \"greater than\".",
        "- `<<happy>` repeat 1 (`3_double_open.wav`): clearly says \"less than\".",
        "- `<happy>>` repeat 1 (`4_double_close.wav`): clearly says \"greater than\".",
        "- `<happy/>` repeat 1 (`5_slash.wav`): clearly says \"less than\" and \"greater than\".",
        "- Confirmed by ear for those five clips only. The other 60 clips from this run were not listened to and stay suspects.",
        "- The word \"happy\" is not confirmed by ear. `हैप्पी` appears in Saaras transcripts only.",
        "",
        "## Method",
        "",
        "- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call.",
        "- Detector: tokenize the transcript and the sentence (punctuation becomes spaces, case ignored). "
        "Spelling variants `ये` and `बिलकुल` count as `यह` and `बिल्कुल` (Saaras wrote these variants in this run). "
        "Match the sentence words in order inside the transcript. Every transcript "
        "word not used in that match is an added word, at any position in the transcript, not only at the start. "
        "A clip is flagged when it has at least one added word. Sentence words left unmatched are listed separately.",
        "- Reordered sentence words are not used in the order match, so they also count as added words.",
        "- Every clip is cached by the full request and repeat number. Earlier probes may be reused "
        "(the no-prefix control reuses the stray bracket control clips when they exist).",
        "",
        "## Summary",
        "",
        "| prefix | note | text chars | clips with added words | clips with missing sentence words | warnings | one clip confirmed by ear |",
        "|---|---|---|---|---|---|---|",
    ]
    for cond in run["conditions"]:
        rows = cond["rows"]
        n, flagged, missing, _ = summarize(rows)
        warns = sorted({json.dumps(r["warnings"], ensure_ascii=False) for r in rows})
        name = f"`{cond['prefix']}`" if cond["prefix"] else "(no prefix)"
        ear = CONFIRMED_BY_EAR.get((cond["prefix"], 1))
        ear_cell = f"yes: repeat 1 {ear[1]}" if ear else "no"
        lines.append(
            f"| {name} | {cond['note']} | {len(text_of(cond['prefix']))} | {flagged} of {n} | "
            f"{missing} of {n} | {', '.join(f'`{w}`' for w in warns)} | {ear_cell} |"
        )
    lines.append("")

    for cond in run["conditions"]:
        rows = cond["rows"]
        n, flagged, missing, ok = summarize(rows)
        warns = sorted({json.dumps(r["warnings"], ensure_ascii=False) for r in rows})
        name = f"`{cond['prefix']}`" if cond["prefix"] else "(no prefix)"
        ear = CONFIRMED_BY_EAR.get((cond["prefix"], 1))
        lines += [
            f"### {name} ({cond['note']})",
            "",
            f"Text: `{text_of(cond['prefix'])}` ({len(text_of(cond['prefix']))} chars).",
            f"Clips with added words anywhere: {flagged} of {n} ({ok} clips transcribed). "
            f"Clips with missing sentence words: {missing} of {n}.",
            f"Warnings seen: {', '.join(f'`{w}`' for w in warns)}.",
        ]
        if ear:
            lines.append(
                f"Listening check: repeat 1 is confirmed by ear ({ear[0]}): {ear[1]}. "
                "Other repeats were not listened to."
            )
        lines += [
            "",
            "| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for r in rows:
            if r["status_code"] != 200:
                lines.append(
                    f"| {r['repeat']} | {r['request_id']} | {json.dumps(r['warnings'], ensure_ascii=False)} | "
                    f"HTTP {r['status_code']}: {r['error']} | - | - | - | - |"
                )
                continue
            stt = r.get("stt") or {}
            if stt.get("request_id"):
                stt_id = stt["request_id"]
            elif "error" in stt:
                stt_id = "error: " + str(stt["error"])[:200]
            else:
                stt_id = "-"
            missing_text = " ".join(r["missing"]) if r["missing"] else "(none)"
            lines.append(
                f"| {r['repeat']} | {r['request_id']} | `{json.dumps(r['warnings'], ensure_ascii=False)}` | "
                f"`{r['transcript']}` | {added_text(r)} | {missing_text} | {stt_id} | "
                f"`data/raw/{r['audio_file']}` |"
            )
        lines.append("")

    lines += [
        "## Open questions",
        "",
        "- The user listened to five clips (repeat 1 of each flagged prefix): every clip clearly says "
        "\"less than\", \"greater than\" or both. They are confirmed by ear for those five clips only. "
        "The other 60 clips from this run were not listened to and stay suspects.",
        "- The word \"happy\" is not confirmed by ear. `हैप्पी` appears in Saaras transcripts only.",
        "- The detector flags reordered sentence words as added words too, because they do not match the sentence order.",
        "- Status codes, warnings and transcripts are real responses; audio files are in `data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Hunt tag typos (suspect report).")
    parser.add_argument("--plan", action="store_true", help="Print the plan and exit.")
    parser.add_argument("--yes", action="store_true", help="Skip the confirmation prompt.")
    parser.add_argument("--stamp", default=None,
                        help="Rewrite findings from a saved run JSON without API calls.")
    args = parser.parse_args()

    if args.stamp:
        raw_path = RAW_DIR / f"typo_hunt_run_{args.stamp}.json"
        run = json.loads(raw_path.read_text(encoding="utf-8"))
        write_findings(run, os.environ.get("TTS_MODEL_ID"))
        raw_path.write_text(
            clean(json.dumps(run, ensure_ascii=False, indent=2), os.environ.get("TTS_MODEL_ID")),
            encoding="utf-8",
        )
        print(f"Findings rewritten from {raw_path}")
        return 0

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
    run = {"timestamp_utc": stamp, "conditions": []}

    for index, cond in enumerate(CONDITIONS, start=1):
        rows = []
        print(f"\n== {cond['prefix'] if cond['prefix'] else '(no prefix)'} ({cond['note']}) ==")
        for repeat in range(1, REPEATS + 1):
            row = measure_clip(index, cond, repeat, stamp, model_id, api_key)
            rows.append(row)
            print(
                f"  r{repeat}: status={row['status_code']} tts_id={row['request_id']} "
                f"warnings={row['warnings']} added={row['added_words']} missing={row['missing']} "
                f"transcript={row['transcript']}"
            )
        run["conditions"].append({"label": cond["label"], "prefix": cond["prefix"],
                                  "note": cond["note"], "rows": rows})

    raw_path = RAW_DIR / f"typo_hunt_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    write_findings(run, model_id)
    print(f"\nRun data: {raw_path}")
    print(f"Findings saved to: {FINDINGS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
