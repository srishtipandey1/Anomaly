"""Hunt hyphenated ranges: spoken ranges as one number (suspect report).

Tests seven range forms ("5-10", "5 - 10", "5–10", "2-3 दिन", "₹500-1000",
"10-15 mg", "3-0") inside short Hindi sentences and one spelled-out control
("5 से 10"). Each input runs 3 times (repeats) on two models:
  - sarvam-latest-tts (model from TTS_MODEL_ID)
  - bulbul:v4-flash
Both use the same Hindi voice simran_hi_narration. Every clip gets one REST
TTS call and one Saaras (saaras:v4, hi-IN, transcribe) call.

The detector parses the written input for its digit tokens and compares each
transcript with it: a lost digit, a changed amount, or the same digits in a
different grouping (for example "5-10" spoken as "510") is flagged. The
control row is a reference and is never flagged. Warnings are recorded for
every clip. One clip per input per model (repeat 1) is copied to
data/raw/listen/ranges/. All results are suspects until a person listens.
"""

import argparse
import base64
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT))

from src.meaning_hunt import compare, parse_meaning  # noqa: E402
from src.stt import transcribe  # noqa: E402
from src.typo_hunt import (  # noqa: E402
    CACHE_DIR,
    LANGUAGE,
    RAW_DIR,
    cache_key,
    clean,
    env_values,
    request_with_retries,
)

REPEATS = 3
HARD_MAX_TTS_CALLS = 60
HARD_MAX_CHARS = 4000
SPEAKER = "simran_hi_narration"
BULBUL_MODEL = "bulbul:v4-flash"
LATEST_PUBLIC = "sarvam-latest-tts"
LISTEN_DIR = RAW_DIR / "listen" / "ranges"
FINDINGS = ROOT / "findings" / "ranges.md"
CONTROL_ID = "control_5_se_10"

MODELS = [
    ("latest", f"latest ({LATEST_PUBLIC})"),
    ("bulbul", BULBUL_MODEL),
]

CASES = [
    {"id": "range_5_10", "note": "plain hyphen, tablets", "text": "खुराक 5-10 गोलियां हैं।"},
    {"id": "range_5_sp_10", "note": "spaced hyphen", "text": "खुराक 5 - 10 गोलियां हैं।"},
    {"id": "range_5_ndash_10", "note": "en dash", "text": "खुराक 5–10 गोलियां हैं।"},
    {"id": "range_2_3_days", "note": "2-3 days", "text": "इलाज 2-3 दिन चलेगा।"},
    {"id": "range_rupee_500_1000", "note": "rupee range", "text": "कीमत ₹500-1000 है।"},
    {"id": "range_10_15_mg", "note": "10-15 mg dose", "text": "दवा 10-15 mg है।"},
    {"id": "range_3_0", "note": "score 3-0", "text": "स्कोर 3-0 है।"},
    {"id": CONTROL_ID, "note": "spelled-out control with से", "text": "खुराक 5 से 10 गोलियां हैं।"},
]

# User listening checks of all 16 repeat-1 clips in data/raw/listen/ranges/
# (both models gave the same hearing): case_id -> what the user heard.
EAR_HEARD = {
    "range_5_10": 'heard "पाँच एक शून्य" (five one zero)',
    "range_5_sp_10": 'heard "पाँच दस"',
    "range_5_ndash_10": 'heard "पाँच दस"',
    "range_2_3_days": "sounded fine",
    "range_rupee_500_1000": 'heard "पाँच सौ", then "rupees" spelled letter by letter, '
                            'then "one zero zero zero"',
    "range_10_15_mg": 'heard "एक शून्य एक पाँच mg" (one zero one five mg)',
    "range_3_0": "sounded fine",
    CONTROL_ID: "sounded fine",
}


def model_id_for(key, env_model_id):
    return env_model_id if key == "latest" else BULBUL_MODEL


def payload_for_model(model, text):
    return {
        "model": model,
        "text": text,
        "language_code": LANGUAGE,
        "speaker": SPEAKER,
    }


def rest_call_for(model, label, text, repeat, model_id, api_key):
    payload = payload_for_model(model, text)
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
        "model": model,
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


def save_audio(stored, stamp, index, model_key, case_id, repeat):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    path = RAW_DIR / f"ranges_{stamp}_{index:03d}_{model_key}_{case_id}_{rid}_r{repeat}.wav"
    path.write_bytes(data)
    return path


def measure_row(index, model_key, model, case, repeat, stamp, model_id, api_key, calls):
    text = case["text"]
    payload = payload_for_model(model, text)
    cached_path = CACHE_DIR / f"probe_{cache_key(payload, repeat)}.json"
    if not cached_path.exists():
        if calls["tts"] >= HARD_MAX_TTS_CALLS or calls["chars"] + len(text) > HARD_MAX_CHARS:
            return {
                "model_key": model_key, "case_id": case["id"], "form": case["id"],
                "input": text, "repeat": repeat, "skipped": "hard limit reached",
            }
    stored = rest_call_for(model, f"ranges_{model_key}_{case['id']}", text, repeat,
                           model_id, api_key)
    if not stored.get("cached"):
        calls["tts"] += 1
        calls["chars"] += len(text)
    else:
        calls["cached"] += 1
    path = save_audio(stored, stamp, index, model_key, case["id"], repeat)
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
    return {
        "model_key": model_key,
        "case_id": case["id"],
        "form": case["id"],
        "input": text,
        "chars": len(text),
        "repeat": repeat,
        "status_code": stored.get("status_code"),
        "request_id": stored.get("request_id"),
        "warnings": stored.get("warnings"),
        "warnings_present": stored.get("warnings") is not None,
        "error": stored.get("error_text") or stored.get("response_text"),
        "tts_cached": stored.get("cached"),
        "audio_file": path.name if path else None,
        "stt": stt,
        "transcript": transcript,
    }


def plan_text():
    env_model_id, _ = env_values()
    total_calls = len(CASES) * REPEATS * len(MODELS)
    total_chars = sum(len(case["text"]) for case in CASES) * REPEATS * len(MODELS)
    cached = 0
    for key, _label in MODELS:
        model = model_id_for(key, env_model_id)
        for case in CASES:
            for repeat in range(1, REPEATS + 1):
                pay = payload_for_model(model, case["text"])
                if (CACHE_DIR / f"probe_{cache_key(pay, repeat)}.json").exists():
                    cached += 1
    new_calls = total_calls - cached
    lines = [
        f"Language: {LANGUAGE}. Speaker on both models: {SPEAKER}.",
        f"Models: {LATEST_PUBLIC} and {BULBUL_MODEL}. Repeats per input per model: {REPEATS}.",
        "",
        "Inputs (short Hindi sentences):",
    ]
    for case in CASES:
        lines.append(f"  {case['id']}: {case['note']}")
        lines.append(f"    {case['text']}  ({len(case['text'])} chars)")
    lines += [
        "",
        f"Plan: {len(CASES)} inputs x {REPEATS} repeats x {len(MODELS)} models = "
        f"{total_calls} TTS calls + up to {total_calls} Saaras calls, {total_chars} TTS input chars.",
        f"Cache: {cached} TTS call(s) already cached, so up to {new_calls} new TTS calls "
        f"+ {new_calls} new Saaras calls.",
        f"Characters: {total_chars} TTS input chars for the full plan.",
        f"Hard limit: {HARD_MAX_TTS_CALLS} TTS calls and {HARD_MAX_CHARS} TTS input chars; "
        "this plan is under both.",
        "Detector compares every transcript with the written input's digit tokens and flags "
        "lost digits, changed amount, or changed grouping (for example 5-10 -> 510). "
        "All clips stay suspects. Warnings are recorded for every clip.",
        "Copy one clip per input per model (repeat 1, 16 wav files) to data/raw/listen/ranges/.",
        f"Voice note: {BULBUL_MODEL} takes persona IDs (for example simran_en_customer); "
        f"simran_hi_narration is the same Simran/Hindi/narration persona as on the latest model. "
        "If the first bulbul:v4-flash call returns 400, the run stops and shows the error.",
    ]
    if total_calls > HARD_MAX_TTS_CALLS or total_chars > HARD_MAX_CHARS:
        raise RuntimeError("Plan is over the hard limit.")
    return "\n".join(lines)


def apply_detector(run):
    """Recompute flags from transcripts and copy one clip per input per model."""
    LISTEN_DIR.mkdir(parents=True, exist_ok=True)
    for model in run["models"]:
        for case in model["cases"]:
            expected = parse_meaning(case["text"])
            # A range separator (including a spaced hyphen in "5 - 10") is not a minus.
            expected["minus"] = False
            for row in case["rows"]:
                row["flags"] = []
                row["flagged"] = False
                row["parse"] = None
                row["listen_copy"] = None
                if row.get("skipped"):
                    continue
                if row.get("transcript") is not None:
                    row["parse"] = parse_meaning(row["transcript"])
                    row["parse"]["minus"] = False
                if case["id"] != CONTROL_ID and row["parse"] is not None:
                    row["flags"] = compare(expected, row["parse"])
                    row["flagged"] = bool(row["flags"])
                if row["repeat"] == 1 and row.get("audio_file"):
                    src = RAW_DIR / row["audio_file"]
                    dest = LISTEN_DIR / f"{model['key']}_{case['id']}_r1.wav"
                    if src.is_file():
                        shutil.copyfile(src, dest)
                        row["listen_copy"] = f"data/raw/listen/ranges/{dest.name}"


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def warning_counts(rows):
    counts = {}
    for r in rows:
        key = json.dumps(r.get("warnings"), ensure_ascii=False)
        counts[key] = counts.get(key, 0) + 1
    return ", ".join(f"`{k}` x{v}" for k, v in counts.items())


def write_findings(run, model_id):
    apply_detector(run)
    calls = run.get("calls") or {}
    lines = [
        "# Hyphenated range hunt: spoken ranges",
        "",
        f"Run (UTC): {run['timestamp_utc']}. Models: {LATEST_PUBLIC} and {BULBUL_MODEL}. "
        f"Speaker on both models: {SPEAKER}. Language: {LANGUAGE}.",
        f"Inputs: {len(CASES)} (seven range forms and one spelled-out control). "
        f"Repeats per input per model: {REPEATS}.",
        "",
        "Status: all 16 repeat-1 clips in `data/raw/listen/ranges/` are confirmed by ear. "
        "All 32 repeat-2/3 clips are SUSPECT: no person has listened to them. "
        "A flag is a possible meaning change seen in the Saaras transcript, not a confirmed bug.",
        "",
        "## User listening note",
        "",
        "- The user listened to all 16 clips in `data/raw/listen/ranges/` (repeat 1 of every "
        "input on both models). On both models:",
    ]
    for case in CASES:
        lines.append(f"  - `{case['id']}` (`{case['text']}`): {EAR_HEARD[case['id']]}.")
    lines += [
        "",
        "## Method",
        "",
        "- Each input is a short Hindi sentence with a range written in symbols, plus one "
        "control where the range is spelled out with `से` (`खुराक 5 से 10 गोलियां हैं।`).",
        f"- Each input runs {REPEATS} times on each model: {LATEST_PUBLIC} (model from "
        f"`TTS_MODEL_ID`) and {BULBUL_MODEL}. Both use the Hindi voice `{SPEAKER}`; on "
        f"{BULBUL_MODEL} that persona ID matches the same Simran/Hindi/narration voice.",
        "- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) "
        "call. All responses are cached by the full request and repeat number.",
        "- The detector parses the written input for its digit tokens (for example `5-10` -> "
        "tokens `5`, `10`; signature `510`) and parses each transcript the same way. "
        "A range separator is treated as a separator, not as a minus sign (also for `5 - 10`). Flags: "
        "`lost_digit` (transcript digit signature is shorter than the input's), "
        "`changed_amount` (digit signature differs in another way, or the same digits are "
        "grouped differently, for example `5-10` written as `510`). A transcript that says "
        "the two numbers separately in any format (digits or number words) is not flagged. "
        f"The control row (`{CONTROL_ID}`) is a reference and is never flagged.",
        "- Warnings from the TTS response are recorded for every clip.",
        "- One clip per input per model (repeat 1) is copied to `data/raw/listen/ranges/`.",
        "",
        "## Summary",
        "",
        "| model | case | input | clips flagged | flags seen | warnings (per clip) | confirmed by ear |",
        "|---|---|---|---|---|---|---|",
    ]
    for model in run["models"]:
        for case in model["cases"]:
            rows = [r for r in case["rows"] if not r.get("skipped")]
            flagged = [r for r in rows if r.get("flagged")]
            flag_names = sorted({f for r in flagged for f in r["flags"]})
            ear = f"1 of {len(rows)} (repeat 1: {EAR_HEARD[case['id']]})"
            lines.append(
                f"| {model['label']} | {case['id']} | `{cell(case['text'])}` | "
                f"{len(flagged)} of {len(rows)} | {', '.join(flag_names) or '(none)'} | "
                f"{warning_counts(rows)} | {ear} |"
            )
    lines.append("")

    for model in run["models"]:
        lines += [
            f"## {model['label']} ({SPEAKER})",
            "",
        ]
        for case in model["cases"]:
            expected = parse_meaning(case["text"])
            rows = [r for r in case["rows"] if not r.get("skipped")]
            flagged = [r for r in rows if r.get("flagged")]
            lines += [
                f"### {case['id']} ({case['note']})",
                "",
                f"Input: `{case['text']}` ({len(case['text'])} chars). "
                f"Expected digit tokens: `{', '.join(expected['tokens']) or '(none)'}`; "
                f"signature `{expected['digits'] or '(none)'}`.",
                f"Flagged: {len(flagged)} of {len(rows)}.",
                "",
                "| repeat | input | transcript | digits expected | digits got | flags | warnings | "
                "ear check | TTS request_id | STT request_id | audio | copied to |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|",
            ]
            for row in case["rows"]:
                if row.get("skipped"):
                    lines.append(
                        f"| {row['repeat']} | `{cell(row['input'])}` | "
                        f"skipped: {row['skipped']} | - | - | - | - | - | - | - | - | - |"
                    )
                    continue
                warns = f"`{json.dumps(row.get('warnings'), ensure_ascii=False)}`"
                if row.get("status_code") != 200 or row.get("transcript") is None:
                    stt = row.get("stt") or {}
                    stt_id = stt.get("request_id") or (
                        f"error: {stt.get('error')}" if "error" in stt else "-"
                    )
                    lines.append(
                        f"| {row['repeat']} | `{cell(row['input'])}` | "
                        f"no transcript (HTTP {row.get('status_code')}: {cell(row.get('error'))}) | "
                        f"`{expected['digits']}` | - | - | {warns} | not listened | "
                        f"{row.get('request_id') or '-'} | {cell(stt_id)} | - | - |"
                    )
                    continue
                p = row["parse"] or {"digits": ""}
                stt = row.get("stt") or {}
                stt_id = stt.get("request_id") or ("error" if "error" in stt else "-")
                audio = f"`data/raw/{row['audio_file']}`" if row.get("audio_file") else "-"
                copied = f"`{row['listen_copy']}`" if row.get("listen_copy") else "-"
                if case["id"] == CONTROL_ID:
                    flags = "control (not flagged)"
                else:
                    flags = ", ".join(row["flags"]) or "(none)"
                if row["repeat"] == 1:
                    ear_cell = f"confirmed by ear: {cell(EAR_HEARD[case['id']])}"
                else:
                    ear_cell = "not listened (suspect)"
                lines.append(
                    f"| {row['repeat']} | `{cell(row['input'])}` | `{cell(row['transcript'])}` | "
                    f"`{expected['digits']}` | `{cell(p['digits'] or '(none)')}` | {flags} | "
                    f"{warns} | {ear_cell} | {row.get('request_id') or '-'} | {stt_id} | "
                    f"{audio} | {copied} |"
                )
            lines.append("")

    lines += [
        "## Calls",
        "",
        f"- New TTS calls this run: {calls.get('tts', 0)}. TTS input chars: {calls.get('chars', 0)}. "
        f"Cached TTS calls reused: {calls.get('cached', 0)}.",
        f"- Saaras calls: one per transcribed clip, up to "
        f"{len(CASES) * REPEATS * len(MODELS)}.",
        "",
        "## Open questions",
        "",
        "- The 16 repeat-1 clips are confirmed by ear. Repeats 2 and 3 (32 clips) are "
        "suspects; no person has listened to them.",
        "- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; "
        "a flag is a possible meaning change in the transcript, not proof that the audio changed meaning.",
        "- The detector compares against the written input's digit tokens; it does not know "
        "spoken range words other than the number words parsed by the shared parser.",
        "- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Hunt hyphenated ranges on two TTS models.")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--stamp", default=None, help="Rewrite findings from a saved run JSON (no API calls).")
    args = parser.parse_args()

    env_model_id = os.environ.get("TTS_MODEL_ID")
    if args.stamp:
        raw_path = RAW_DIR / f"ranges_run_{args.stamp}.json"
        run = json.loads(raw_path.read_text(encoding="utf-8"))
        write_findings(run, env_model_id)
        raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), env_model_id),
                            encoding="utf-8")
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
    calls = {"tts": 0, "chars": 0, "cached": 0}
    run = {
        "timestamp_utc": stamp,
        "speaker": SPEAKER,
        "language_code": LANGUAGE,
        "repeats": REPEATS,
        "models": [],
        "calls": calls,
    }

    index = 0
    for model_key, model_label in MODELS:
        actual_model = model_id_for(model_key, model_id)
        print(f"\n== Model: {model_label} ({SPEAKER}) ==")
        model_entry = {
            "key": model_key,
            "label": model_label,
            "model": LATEST_PUBLIC if model_key == "latest" else BULBUL_MODEL,
            "speaker": SPEAKER,
            "cases": [],
        }
        for case in CASES:
            rows = []
            print(f"\n-- {case['id']} ({case['note']}): {case['text']} --")
            for repeat in range(1, REPEATS + 1):
                index += 1
                row = measure_row(index, model_key, actual_model, case, repeat, stamp,
                                  model_id, api_key, calls)
                rows.append(row)
                if row.get("skipped"):
                    print(f"  r{repeat}: skipped ({row['skipped']})")
                else:
                    print(
                        f"  r{repeat}: status={row['status_code']} warnings={row['warnings']} "
                        f"transcript={row['transcript']}"
                    )
                if (model_key == "bulbul" and case["id"] == CASES[0]["id"]
                        and repeat == 1 and row.get("status_code") != 200):
                    print(f"\n{model_label} rejected the first request.")
                    print(f"Status: {row.get('status_code')}")
                    print(f"Error: {row.get('error')}")
                    print("Stopped before sending more calls. No findings written.")
                    return 1
            model_entry["cases"].append({
                "id": case["id"],
                "note": case["note"],
                "text": case["text"],
                "rows": rows,
            })
        run["models"].append(model_entry)

    write_findings(run, model_id)
    flagged = [
        (model["key"], case["id"], row["repeat"], row["flags"])
        for model in run["models"] for case in model["cases"] for row in case["rows"]
        if row.get("flagged")
    ]
    print(f"\nNew TTS calls: {calls['tts']}, TTS input chars: {calls['chars']}, cached: {calls['cached']}")
    print(f"Flagged clips: {len(flagged)}")
    for model_key, case_id, repeat, flags in flagged:
        print(f"  {model_key} {case_id} r{repeat}: {', '.join(flags)}")
    raw_path = RAW_DIR / f"ranges_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    print(f"Run data: {raw_path}")
    print(f"Findings saved to: {FINDINGS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
