"""Shrink confirmed trigger prefixes and measure the minimal failure rate.

Takes the tag prefixes whose repeat-1 clips were confirmed by ear, removes
characters one at a time until the spoken leak disappears, and records the
minimal triggering input. Repeats each minimal input 10 times in Hindi with a
95% Wilson interval, and checks a minimal input not already tested across
languages in English and Bengali (3 repeats each).

Every clip is cached by the full request and repeat number. Detector:
roundtrip_leak from src/detectors.py. Nothing here upgrades a status by itself.
"""

import argparse
import base64
import hashlib
import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT))

from src.detectors import roundtrip_leak, wilson  # noqa: E402
from src.stt import transcribe  # noqa: E402
from src.typo_hunt import (  # noqa: E402
    CACHE_DIR,
    CONFIRMED_BY_EAR,
    LANGUAGE,
    RAW_DIR,
    SENTENCE,
    SPEAKER,
    clean,
    env_values,
)

REST_URL = "https://api.sarvam.ai/text-to-speech"
TIMEOUT = 90.0
REPEATS = 10
MAX_SHRINK_STEPS = 12
HARD_MAX_TTS_CALLS = 80
HARD_MAX_CHARS = 4000

# Prefixes of the clips confirmed by ear (repeat 1): five tag typos, plus
# <</angry> from probes and one <angry>> clip.
TRIGGERS = ["<happy", "happy>", "<<happy>", "<happy>>", "<happy/>", "<</angry>", "<angry>>"]

# User listening checks on clips from this run: request_id -> (file, what was heard).
CONFIRMED_BY_EAR = {
    "20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d": (
        "data/raw/listen/new/gt_hi_r1.wav",
        'clearly says "greater than" before the sentence',
    ),
}

# Minimal inputs already tested across languages in findings/languages.md.
LANG_TESTED = {"<"}
CROSS_LANGS = [
    ("en-IN", "simran_en_narration", "I don't like this at all."),
    ("bn-IN", "arnab_bn_conversation", "আমার এটা একটুও ভালো লাগছে না।"),
]
CROSS_REPEATS = 3


def payload_for(text, language, speaker):
    return {
        "model": os.environ.get("TTS_MODEL_ID"),
        "text": text,
        "language_code": language,
        "speaker": speaker,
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


def rest_call(payload, repeat, model_id, api_key, calls):
    path = CACHE_DIR / f"probe_{cache_key(payload, repeat)}.json"
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf-8"))
        saved["cached"] = True
        return saved
    if calls["tts"] >= HARD_MAX_TTS_CALLS or calls["chars"] + len(payload["text"]) > HARD_MAX_CHARS:
        raise RuntimeError("Hard limit reached.")
    result, latency_ms = request_with_retries(api_key, payload)
    calls["tts"] += 1
    calls["chars"] += len(payload["text"])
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
        "text": payload["text"],
        "repeat": repeat,
        "status_code": result.status_code,
        "latency_ms": latency_ms,
        "cached": False,
        "request_id": request_id,
        "warnings": body.get("warnings") if isinstance(body, dict) else None,
        "warnings_field_present": isinstance(body, dict) and "warnings" in body,
        "response_json": body if parse_ok else None,
        "response_text": None if parse_ok else result.text[:1000],
        "error_text": error_text,
    }
    path.write_text(clean(json.dumps(stored, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    return stored


def save_audio(stored, stamp, tag, repeat):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    rid = stored.get("request_id") or "no-request-id"
    slug = "".join(ch if ch.isalnum() else "_" for ch in tag)[:40]
    path = RAW_DIR / f"shrink_{stamp}_{slug}_{rid}_r{repeat}.wav"
    path.write_bytes(base64.b64decode(audios[0]))
    return path


def measure(prefix, language, speaker, sentence, repeat, stamp, tag, model_id, api_key, calls):
    text = prefix + sentence
    payload = payload_for(text, language, speaker)
    stored = rest_call(payload, repeat, model_id, api_key, calls)
    path = save_audio(stored, stamp, tag, repeat)
    stt = None
    if path:
        try:
            res = transcribe(path, language, "transcribe", 1)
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
    record = roundtrip_leak(text, sentence, transcript,
                            request_id=stored.get("request_id"), warnings=stored.get("warnings"))
    return {
        "prefix": prefix,
        "text": text,
        "language_code": language,
        "speaker": speaker,
        "repeat": repeat,
        "status_code": stored.get("status_code"),
        "request_id": stored.get("request_id"),
        "warnings": stored.get("warnings"),
        "tts_cached": stored.get("cached"),
        "error": stored.get("error_text") or stored.get("response_text"),
        "audio_file": path.name if path else None,
        "stt": stt,
        "transcript": transcript,
        "leak": bool(record.get("leak")),
        "added_words": record.get("evidence", {}).get("added_words", []),
        "missing_words": record.get("evidence", {}).get("missing_words", []),
        "markup_fragments": record.get("evidence", {}).get("markup_fragments", []),
        "detector_name": record["detector_name"],
        "detector_reason": record["detector_reason"],
        "proof": record.get("evidence", {}).get("proof"),
        "status": record["status"],
    }


def shrink_trigger(trigger, stamp, model_id, api_key, calls):
    attempts = []
    current = trigger
    changed = True
    steps = 0
    while changed and current and steps < MAX_SHRINK_STEPS:
        changed = False
        for i in range(len(current)):
            if steps >= MAX_SHRINK_STEPS:
                break
            candidate = current[:i] + current[i + 1:]
            try:
                row = measure(candidate, LANGUAGE, SPEAKER, SENTENCE, 1, stamp,
                              f"shrink_{trigger}", model_id, api_key, calls)
            except RuntimeError as exc:
                attempts.append({"candidate": candidate, "step": steps + 1, "error": str(exc)})
                steps += 1
                break
            steps += 1
            attempts.append({
                "step": steps,
                "candidate": candidate,
                "leak": row["leak"],
                "added_words": row["added_words"],
                "warnings": row["warnings"],
                "request_id": row["request_id"],
                "transcript": row["transcript"],
            })
            if row["leak"]:
                current = candidate
                changed = True
                break
    return current, attempts


def plan_text():
    env_values()
    upper = sum(min(len(t), MAX_SHRINK_STEPS) * 2 for t in TRIGGERS)
    lines = [
        "Shrink triggers (repeat 1 each): " + ", ".join(f"`{t}`" for t in TRIGGERS),
        f"  Greedy character removal, at most {MAX_SHRINK_STEPS} calls per trigger, "
        f"upper bound {upper} TTS + {upper} Saaras calls, ~{upper * (len(SENTENCE) + 3)} chars.",
        f"Repeat each minimal input {REPEATS} times in Hindi ({LANGUAGE}, {SPEAKER}): "
        f"at most {REPEATS} TTS + {REPEATS} Saaras calls per distinct minimal input (cached repeats reused).",
        f"Cross-language check for a minimal input not already tested (already tested: "
        f"{', '.join(sorted(LANG_TESTED)) or 'none'}): " + ", ".join(f"{c} x{CROSS_REPEATS}" for c, _, _ in CROSS_LANGS)
        + f", {len(CROSS_LANGS) * CROSS_REPEATS} TTS + {len(CROSS_LANGS) * CROSS_REPEATS} Saaras calls per new minimal input.",
        f"Hard limit: {HARD_MAX_TTS_CALLS} new TTS calls and {HARD_MAX_CHARS} TTS input chars; the run stops at either.",
        "All results are cached by full request and repeat number. No status is upgraded here.",
    ]
    return "\n".join(lines)


def recompute_row(row):
    sentence = row["text"][len(row["prefix"]):]
    record = roundtrip_leak(row["text"], sentence, row.get("transcript"),
                            request_id=row.get("request_id"), warnings=row.get("warnings"))
    row["leak"] = bool(record.get("leak"))
    row["added_words"] = record.get("evidence", {}).get("added_words", [])
    row["missing_words"] = record.get("evidence", {}).get("missing_words", [])
    row["markup_fragments"] = record.get("evidence", {}).get("markup_fragments", [])
    row["detector_name"] = record["detector_name"]
    row["detector_reason"] = record["detector_reason"]
    row["proof"] = record.get("evidence", {}).get("proof")
    row["status"] = record["status"]
    return row


def write_findings(run, model_id):
    # Recompute every record from the saved transcript and current detector.
    for data in run["repeat_results"].values():
        for r in data["rows"]:
            recompute_row(r)
        data["leaks"] = sum(1 for r in data["rows"] if r["leak"])
        data["n"] = len(data["rows"])
        data["rate"] = round(data["leaks"] / data["n"], 4) if data["n"] else None
        data["ci"] = wilson(data["leaks"], data["n"]) if data["n"] else None
    for item in run["cross_results"]:
        for r in item["rows"]:
            recompute_row(r)
    lines = [
        "# Shrinking and failure rates (suspect records, transcript only)",
        "",
        f"Run (UTC): {run['timestamp_utc']}. Model: sarvam-latest-tts. Hindi speaker: {SPEAKER}. "
        f"Sentence: `{SENTENCE}`.",
        "",
        "Status: records are detector outputs. The repeat-1 triggers were confirmed by ear earlier. One clip "
        "from this run, the repeat-1 clip of `>`, was listened to and confirmed by ear (see its listening check). "
        "Every other leak here is transcript only: Saaras transcribed the markup literal as speech, and no person "
        "listened to the clip.",
        "",
        "## Method",
        "",
        "- Shrinker: start from a trigger prefix confirmed by ear, remove one character at a time, keep the "
        "removal when transcript-only leakage is still present, stop when no single removal leaks. At most "
        f"{MAX_SHRINK_STEPS} calls per trigger.",
        "- Minimal input: repeat it 10 times in Hindi (`repeat` 1-10, cache keys include the repeat number). "
        "Failure rate = clips with transcript-only leakage / clips, 95% Wilson interval.",
        "- Cross-language: a minimal input not already tested in `findings/languages.md` runs 3 times in English "
        "and Bengali with the same translated sentences and speakers as `findings/languages.md`.",
        "- Detector: `roundtrip_leak` (`src/detectors.py`). Added words = transcript words not in the sentence; "
        "markup fragments = tag/markup syntax in the input. Leak = added words present and markup fragment present.",
        "",
        "## Shrink results",
        "",
        "| trigger | starts leaking | minimal prefix | chars | leak after shrink | calls used |",
        "|---|---|---|---|---|---|",
    ]
    for item in run["shrinks"]:
        lines.append(
            f"| `{item['trigger']}` | 1 of 1 | `{item['minimal']}` | {len(item['minimal'])} | "
            f"{'yes' if item['minimal_leaks'] else 'no'} | {item['calls']} |"
        )
    measured = [p for p, d in run["repeat_results"].items() if d["leaks"] > 0]
    if measured:
        shortest = min(len(p) for p in measured)
        shortest_list = ", ".join(f"`{p}`" for p in measured if len(p) == shortest)
        largest = [f"`{p}`" for p in measured if len(p) > shortest]
        lines += [
            "",
            f"Shortest prefix with a measured leak: {shortest_list} ({shortest} char). Greedy shrink stopped at "
            f"longer local minima for some triggers ({', '.join(largest) or 'none'}); the shorter prefix above "
            "supersedes them as the minimal input.",
        ]
    lines += ["", "## Minimal inputs: failure rate in Hindi", ""]
    lines += [
        "| minimal prefix | clips with leak | failure rate | 95% Wilson interval | warnings seen |",
        "|---|---|---|---|---|",
    ]
    for p, data in run["repeat_results"].items():
        warns = sorted({json.dumps(r["warnings"], ensure_ascii=False) for r in data["rows"]})
        rate = f"{data['rate']:.0%}"
        ci = data["ci"]
        ci_text = f"{ci[0]:.2f} to {ci[1]:.2f}" if ci else "n/a"
        lines.append(
            f"| `{p}` | {data['leaks']} of {data['n']} | {rate} | {ci_text} | {', '.join(f'`{w}`' for w in warns)} |"
        )
    lines.append("")
    if run.get("earlier"):
        for note in run["earlier"]:
            lines.append(f"- {note}")
        lines.append("")

    for p, data in run["repeat_results"].items():
        lines += [
            f"### Minimal input `{p}` repeated in Hindi",
            "",
            f"Leaks: {data['leaks']} of {data['n']} (rate {data['rate']:.2f}, 95% Wilson interval "
            f"{data['ci']}).",
            "",
            "| repeat | TTS request_id | warnings | transcript | added words | proof | STT request_id | audio |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for r in data["rows"]:
            stt = r.get("stt") or {}
            stt_id = stt.get("request_id") or ("error" if "error" in stt else "-")
            tr = r["transcript"]
            lines.append(
                f"| {r['repeat']} | {r['request_id']} | `{json.dumps(r['warnings'], ensure_ascii=False)}` | "
                f"{'`' + tr + '`' if tr is not None else '(no transcript)'} | "
                f"{', '.join(r['added_words']) or '(none)'} | {r['proof'] or 'none'} | {stt_id} | "
                f"`data/raw/{r['audio_file']}` |"
            )
        for r in data["rows"]:
            ear = CONFIRMED_BY_EAR.get(r["request_id"])
            if ear:
                lines.append(
                    f"Listening check: repeat {r['repeat']} is confirmed by ear ({ear[0]}): {ear[1]}. "
                    "Other repeats were not listened to."
                )
        lines.append("")

    if run["cross_results"]:
        lines += [
            "## Cross-language check of the minimal input",
            "",
            "| minimal prefix | language | speaker | text | clips with leak | warnings |",
            "|---|---|---|---|---|---|",
        ]
        for item in run["cross_results"]:
            leaks = sum(1 for r in item["rows"] if r["leak"])
            warns = sorted({json.dumps(r["warnings"], ensure_ascii=False) for r in item["rows"]})
            lines.append(
                f"| `{item['prefix']}` | {item['language_code']} | `{item['speaker']}` | `{item['text']}` | "
                f"{leaks} of {len(item['rows'])} | {', '.join(f'`{w}`' for w in warns)} |"
            )
        lines += ["", "| minimal prefix | language | repeat | TTS request_id | transcript | added words | proof | STT request_id |", "|---|---|---|---|---|---|---|---|"]
        for item in run["cross_results"]:
            for r in item["rows"]:
                stt = r.get("stt") or {}
                stt_id = stt.get("request_id") or ("error" if "error" in stt else "-")
                lines.append(
                    f"| `{item['prefix']}` | {item['language_code']} | {r['repeat']} | {r['request_id']} | "
                    f"{'`' + r['transcript'] + '`' if r['transcript'] is not None else '(no transcript)'} | "
                    f"{', '.join(r['added_words']) or '(none)'} | {r['proof'] or 'none'} | {stt_id} |"
                )
        lines.append("")

    lines += ["## Shrink steps", ""]
    for item in run["shrinks"]:
        lines += [
            f"### Trigger `{item['trigger']}` -> minimal `{item['minimal']}`",
            "",
            "| step | candidate prefix | leak | added words | warnings | TTS request_id | transcript |",
            "|---|---|---|---|---|---|---|",
        ]
        for a in item["attempts"]:
            if "error" in a:
                lines.append(f"| {a['step']} | `{a['candidate']}` | skipped: {a['error']} | - | - | - | - |")
                continue
            tr = a.get("transcript")
            lines.append(
                f"| {a['step']} | `{a['candidate']}` | {'yes' if a['leak'] else 'no'} | "
                f"{', '.join(a['added_words']) or '(none)'} | `{json.dumps(a['warnings'], ensure_ascii=False)}` | "
                f"{a['request_id']} | {'`' + tr + '`' if tr is not None else '(no transcript)'} |"
            )
        lines.append("")

    lines += [
        "## Open questions",
        "",
        "- The repeat-1 clip of `>` (request_id 20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d) was listened to "
        "and confirmed by ear; no other clip from this run was listened to. The triggers themselves were "
        "confirmed by ear at repeat 1 earlier.",
        "- Every other leak in this run is transcript only (Saaras wrote the markup literal); no person "
        "listened to it.",
        "- The greedy shrinker removes one character at a time and can stop at a longer local minimum (for "
        "example `app>` or `gy>`); the shorter measured prefix (`<` or `>`) is reported as the minimal input.",
        "- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.",
        "",
    ]
    out = ROOT / "findings" / "shrink.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(clean("\n".join(lines), model_id), encoding="utf-8")
    return out


def main():
    parser = argparse.ArgumentParser(description="Shrink tag triggers and measure rates.")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--stamp", default=None, help="Rewrite findings from a saved run JSON (no API calls).")
    args = parser.parse_args()

    model_id = os.environ.get("TTS_MODEL_ID")
    if args.stamp:
        raw_path = RAW_DIR / f"shrink_run_{args.stamp}.json"
        run = json.loads(raw_path.read_text(encoding="utf-8"))
        out = write_findings(run, model_id)
        print(f"Findings rewritten from {raw_path} -> {out}")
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
    calls = {"tts": 0, "chars": 0}
    run = {"timestamp_utc": stamp, "shrinks": [], "repeat_results": {}, "cross_results": [],
           "earlier": []}

    for trigger in TRIGGERS:
        print(f"\nShrinking `{trigger}` ...")
        try:
            minimal, attempts = shrink_trigger(trigger, stamp, model_id, api_key, calls)
        except RuntimeError as exc:
            print(f"  stopped: {exc}")
            run["shrinks"].append({"trigger": trigger, "minimal": trigger, "minimal_leaks": False,
                                   "calls": len(attempts), "attempts": attempts, "stopped": str(exc)})
            continue
        check = measure(minimal, LANGUAGE, SPEAKER, SENTENCE, 1, stamp, f"verify_{trigger}",
                        model_id, api_key, calls)
        print(f"  attempts={len(attempts)} minimal=`{minimal}` leaks={check['leak']}")
        run["shrinks"].append({"trigger": trigger, "minimal": minimal, "minimal_leaks": check["leak"],
                               "calls": len(attempts), "attempts": attempts})

    minimals = sorted({s["minimal"] for s in run["shrinks"] if s["minimal_leaks"]},
                      key=lambda p: (len(p), p))
    print(f"\nMinimal inputs: {minimals}")
    for prefix in minimals:
        rows = []
        try:
            for repeat in range(1, REPEATS + 1):
                row = measure(prefix, LANGUAGE, SPEAKER, SENTENCE, repeat, stamp, "minimal",
                              model_id, api_key, calls)
                rows.append(row)
                print(f"  minimal `{prefix}` r{repeat}: leak={row['leak']} warnings={row['warnings']} "
                      f"added={row['added_words']} transcript={row['transcript']}")
        except RuntimeError as exc:
            print(f"  stopped at r{len(rows) + 1}: {exc}")
        leaks = sum(1 for r in rows if r["leak"])
        n = len(rows)
        run["repeat_results"][prefix] = {
            "leaks": leaks, "n": n, "rate": round(leaks / n, 4) if n else None,
            "ci": wilson(leaks, n) if n else None, "rows": rows,
        }

    for prefix in minimals:
        if prefix in LANG_TESTED:
            continue
        for language, speaker, sentence in CROSS_LANGS:
            rows = []
            try:
                for repeat in range(1, CROSS_REPEATS + 1):
                    row = measure(prefix, language, speaker, sentence, repeat, stamp, "cross",
                                  model_id, api_key, calls)
                    rows.append(row)
                    print(f"  cross `{prefix}` {language} r{repeat}: leak={row['leak']} "
                          f"warnings={row['warnings']} added={row['added_words']} "
                          f"transcript={row['transcript']}")
            except RuntimeError as exc:
                print(f"  cross stopped: {exc}")
            if rows:
                run["cross_results"].append({
                    "prefix": prefix, "language_code": language, "speaker": speaker,
                    "text": prefix + sentence, "rows": rows,
                })

    if "<" in run["repeat_results"]:
        run["earlier"].append(
            "Earlier Hindi run in `findings/stray_bracket.md`: `<` leaked in 20 of 20 clips (warnings `null`). "
            "Repeats 1-10 above reuse that run's cached clips."
        )
    run["confirmed_by_ear_triggers"] = [list(k) for k in CONFIRMED_BY_EAR.keys()]
    raw_path = RAW_DIR / f"shrink_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    out = write_findings(run, model_id)
    print(f"\nNew TTS calls this run: {calls['tts']}, TTS input chars: {calls['chars']}")
    print(f"Run data: {raw_path}")
    print(f"Findings saved to: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
