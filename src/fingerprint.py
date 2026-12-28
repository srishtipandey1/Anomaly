"""Compare how three TTS models read the same written numbers (suspect report).

Runs 11 Hindi sentences with a written number form (ranges, decimals, a
fraction, a dose, a temperature range, a school-year range) and one
spelled-out control for each: 22 inputs. Each input runs 3 times on each of
three models:
  - sarvam-latest-tts (model from TTS_MODEL_ID, voice simran_hi_narration)
  - bulbul:v4-flash (voice simran_hi_narration)
  - bulbul:v3 (voice priya: a short-name Hindi female voice from the public
    Sarvam docs; v4 persona IDs are rejected on v3)

Every clip gets one REST TTS call and one Saaras (saaras:v4, hi-IN,
transcribe) call. The detector compares each written-form transcript with
the spelled-out control transcript of the same model and repeat. Each input
is grouped as:
  - "same mistake on all": all three models flag the same mistake
  - "differs by model": at least one model flags and the group is not the same
  - "no mistake": no model flags any repeat
Warnings are recorded for every clip. One repeat-1 clip per input per model
is copied to data/raw/listen/fingerprint/. All results are suspects until a
person listens to them.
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
HARD_MAX_TTS_CALLS = 210
HARD_MAX_CHARS = 8000
LATEST_PUBLIC = "sarvam-latest-tts"
LISTEN_DIR = RAW_DIR / "listen" / "fingerprint"
FINDINGS = ROOT / "findings" / "fingerprint.md"

# Public pay-as-you-go rates (₹ per 1,000 TTS characters; STT ₹0.49/min).
# The latest model's public rate is not listed, so the v4 Flash rate is used
# as an estimate and flagged as such in the plan.
V4_FLASH_RATE = 2.00
V3_RATE = 3.00
STT_RATE_PER_MIN = 0.49
STT_ASSUMED_SECONDS = 5.0

MODELS = [
    {
        "key": "latest",
        "label": f"latest ({LATEST_PUBLIC})",
        "model": None,  # filled from TTS_MODEL_ID
        "public_model": LATEST_PUBLIC,
        "speaker": "simran_hi_narration",
        "rate": V4_FLASH_RATE,
    },
    {
        "key": "flash",
        "label": "bulbul:v4-flash",
        "model": "bulbul:v4-flash",
        "public_model": "bulbul:v4-flash",
        "speaker": "simran_hi_narration",
        "rate": V4_FLASH_RATE,
    },
    {
        "key": "v3",
        "label": "bulbul:v3",
        "model": "bulbul:v3",
        "public_model": "bulbul:v3",
        "speaker": "priya",
        "rate": V3_RATE,
    },
]

CASES = [
    {"id": "r_5_10", "note": "plain hyphen range", "written": "खुराक 5-10 गोलियां हैं।",
     "control": "खुराक पांच से दस गोलियां हैं।"},
    {"id": "r_10_15_mg", "note": "dose range with unit", "written": "दवा 10-15 mg है।",
     "control": "दवा दस से पंद्रह मिलीग्राम है।"},
    {"id": "r_rupee_500_1000", "note": "rupee range", "written": "कीमत ₹500-1000 है।",
     "control": "कीमत पाँच सौ से एक हज़ार रुपये है।"},
    {"id": "r_100_200", "note": "three-digit range", "written": "खुराक 100-200 mg है।",
     "control": "खुराक एक सौ से दो सौ मिलीग्राम है।"},
    {"id": "r_2_5_5_ml", "note": "decimal range", "written": "खुराक 2.5-5 ml है।",
     "control": "खुराक दो दशमलव पांच से पांच मिलीलीटर है।"},
    {"id": "r_1_0_1", "note": "tablet schedule", "written": "खुराक 1-0-1 है।",
     "control": "खुराक एक शून्य एक है।"},
    {"id": "r_1_2", "note": "fraction", "written": "मैंने 1/2 कप दूध पिया।",
     "control": "मैंने आधा कप दूध पिया।"},
    {"id": "r_1_0_mg", "note": "decimal with trailing zero", "written": "दवा 1.0 mg है।",
     "control": "दवा एक मिलीग्राम है।"},
    {"id": "r_0_5_mg", "note": "leading-dot decimal", "written": "दवा .5 mg है।",
     "control": "दवा शून्य दशमलव पांच मिलीग्राम है।"},
    {"id": "r_25_30_deg", "note": "temperature range", "written": "तापमान 25°-30° है।",
     "control": "तापमान पच्चीस से तीस डिग्री है।"},
    {"id": "r_2024_25", "note": "year range", "written": "साल 2024-25 है।",
     "control": "साल दो हज़ार चौबीस से पच्चीस है।"},
]

GROUP_SAME = "same mistake on all"
GROUP_DIFF = "differs by model"
GROUP_NONE = "no mistake"

# User listening checks: repeat 1 of these written clips in
# data/raw/listen/fingerprint/ was listened to. (model_key, case_id) -> what the user heard.
EAR_HEARD = {
    ("latest", "r_0_5_mg"): '"पाँच मिलीग्राम"',
    ("flash", "r_0_5_mg"): '"पाँच मिलीग्राम"',
    ("v3", "r_0_5_mg"): '"पाँच मिलीग्राम"',
    ("v3", "r_10_15_mg"): '"दस से पंद्रह मिलीग्राम"',
    ("latest", "r_2_5_5_ml"): '"दो point पाँच ml"',
    ("flash", "r_2_5_5_ml"): '"दो point पाँच five ml"',
    ("v3", "r_2_5_5_ml"): '"दो दशमलव पाँच से पाँच ml"',
    ("latest", "r_100_200"): '"एक शून्य शून्य दो शून्य शून्य mg"',
    ("v3", "r_100_200"): '"एक सौ से दो सौ मिलीग्राम"',
    ("latest", "r_1_0_1"): '"एक शून्य एक"',
}


def ear_cell(model_key, case_id, variant, repeat):
    if variant == "written" and repeat == 1 and (model_key, case_id) in EAR_HEARD:
        return f"confirmed by ear: heard {EAR_HEARD[(model_key, case_id)]}"
    return "not listened (suspect)"


def make_payload(model_entry, actual_model, text):
    return {
        "model": actual_model,
        "text": text,
        "language_code": LANGUAGE,
        "speaker": model_entry["speaker"],
    }


def rest_call_for(model_entry, actual_model, label, text, repeat, model_id, api_key):
    payload = make_payload(model_entry, actual_model, text)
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
        "model": model_entry["public_model"],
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


def save_audio(stored, stamp, index, model_key, case_id, variant, repeat):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    path = RAW_DIR / (
        f"fingerprint_{stamp}_{index:03d}_{model_key}_{case_id}_{variant}_{rid}_r{repeat}.wav"
    )
    path.write_bytes(data)
    return path


def measure_row(index, model_entry, actual_model, case, variant, repeat, stamp,
                model_id, api_key, calls):
    text = case["written"] if variant == "written" else case["control"]
    payload = make_payload(model_entry, actual_model, text)
    cached_path = CACHE_DIR / f"probe_{cache_key(payload, repeat)}.json"
    if not cached_path.exists():
        if calls["tts"] >= HARD_MAX_TTS_CALLS or calls["chars"] + len(text) > HARD_MAX_CHARS:
            return {
                "model_key": model_entry["key"], "case_id": case["id"], "variant": variant,
                "input": text, "chars": len(text), "repeat": repeat,
                "skipped": "hard limit reached",
            }
    stored = rest_call_for(model_entry, actual_model,
                           f"fingerprint_{model_entry['key']}_{case['id']}_{variant}",
                           text, repeat, model_id, api_key)
    if not stored.get("cached"):
        calls["tts"] += 1
        calls["chars"] += len(text)
    else:
        calls["cached"] += 1
    path = save_audio(stored, stamp, index, model_entry["key"], case["id"], variant, repeat)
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
        "model_key": model_entry["key"],
        "case_id": case["id"],
        "variant": variant,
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


def total_chars():
    return sum(len(c["written"]) + len(c["control"]) for c in CASES) * REPEATS * len(MODELS)


def plan_text():
    env_model_id, _ = env_values()
    total_calls = len(CASES) * 2 * REPEATS * len(MODELS)
    total_tchars = total_chars()
    cached = 0
    for entry in MODELS:
        actual = env_model_id if entry["key"] == "latest" else entry["model"]
        for case in CASES:
            for text in (case["written"], case["control"]):
                payload = make_payload(entry, actual, text)
                for repeat in range(1, REPEATS + 1):
                    if (CACHE_DIR / f"probe_{cache_key(payload, repeat)}.json").exists():
                        cached += 1
    new_calls = total_calls - cached
    tts_cost = 0.0
    for entry in MODELS:
        chars = sum(len(c["written"]) + len(c["control"]) for c in CASES) * REPEATS
        tts_cost += chars / 1000.0 * entry["rate"]
    stt_cost = total_calls * STT_ASSUMED_SECONDS / 60.0 * STT_RATE_PER_MIN
    lines = [
        f"Language: {LANGUAGE}. Repeats per input per model: {REPEATS}.",
        "Models and voices (public docs: bulbul:v3 uses short-name speakers; Hindi female "
        "recommended = priya; v4 persona IDs are rejected on v3):",
    ]
    for entry in MODELS:
        lines.append(f"  - {entry['label']}: speaker {entry['speaker']}")
    lines += [
        "",
        f"Inputs: {len(CASES)} written forms + {len(CASES)} spelled-out controls = "
        f"{len(CASES) * 2} inputs per model.",
    ]
    for case in CASES:
        lines.append(f"  {case['id']}: {case['note']}")
        lines.append(f"    written : {case['written']}  ({len(case['written'])} chars)")
        lines.append(f"    control : {case['control']}  ({len(case['control'])} chars)")
    lines += [
        "",
        f"Plan: {len(CASES) * 2} inputs x {REPEATS} repeats x {len(MODELS)} models = "
        f"{total_calls} TTS calls + up to {total_calls} Saaras calls, {total_tchars} TTS input chars.",
        f"Cache: {cached} TTS call(s) already cached, so up to {new_calls} new TTS calls "
        f"+ {new_calls} new Saaras calls.",
        f"Characters: {total_tchars} TTS input chars for the full plan.",
        f"Hard limit: {HARD_MAX_TTS_CALLS} TTS calls and {HARD_MAX_CHARS} TTS input chars; "
        "this plan is under both.",
        "Estimated credits (pay-as-you-go, public prices):",
        f"  TTS: ₹{tts_cost:.2f} (bulbul:v4-flash ₹{V4_FLASH_RATE:.2f} and bulbul:v3 "
        f"₹{V3_RATE:.2f} per 1,000 chars; the latest model is estimated at the v4 Flash "
        "rate because its public rate is not listed).",
        f"  Saaras: about ₹{stt_cost:.2f} if each clip averages {STT_ASSUMED_SECONDS:.0f} s "
        f"(₹{STT_RATE_PER_MIN:.2f} per minute, billed per second).",
        f"  Total estimate: about ₹{tts_cost + stt_cost:.2f} (plus GST; actual audio lengths may differ).",
        "Detector compares each written-form transcript with its spelled-out control "
        "transcript of the same model and repeat. Each input is grouped as "
        f"\"{GROUP_SAME}\", \"{GROUP_DIFF}\" or \"{GROUP_NONE}\". All clips stay suspects. "
        "Warnings are recorded for every clip.",
        f"Copy one clip per input per model (repeat 1, {len(CASES) * 2 * len(MODELS)} wav files) "
        "to data/raw/listen/fingerprint/.",
        "If the first bulbul:v3 call returns 400, the run stops and shows the error.",
    ]
    if total_calls > HARD_MAX_TTS_CALLS or total_tchars > HARD_MAX_CHARS:
        raise RuntimeError("Plan is over the hard limit.")
    return "\n".join(lines)


def parse_clean(text):
    # Treat common spoken forms of half and "by" as the same words the shared
    # parser already knows.
    normalized = (text or "").replace("हाफ़", "आधा").replace("हाफ", "आधा")
    normalized = normalized.replace("बाय", "बटा")
    parsed = parse_meaning(normalized)
    # Every input here is non-negative; a range hyphen is not a minus sign.
    parsed["minus"] = False
    return parsed


def compare_texts(ref_text, var_text, case_id):
    """Compare a written-form transcript with the control transcript."""
    ref = parse_clean(ref_text)
    var = parse_clean(var_text)
    # A two-digit year suffix (2024-25) and its full form (2024-2025) mean
    # the same thing.
    if (case_id == "r_2024_25" and ref["digits"] == "202425"
            and var["digits"] == "20242025"):
        var["digits"] = "202425"
        var["tokens"] = ref["tokens"]
    flags = compare(ref, var)
    # A decimal range like "2.5 से 5" can collapse into one number "2.55".
    # The digit string matches, but the number of number tokens drops.
    if (not flags and len(ref["tokens"]) > len(var["tokens"])
            and ref["tokens"] and var["tokens"]
            and ref["digits"] == var["digits"]
            and (";" in ref_text or "से" in ref_text or "-" in ref_text
                 or "–" in ref_text or " to " in ref_text.lower()
                 or "टू" in ref_text or "पर" in ref_text)):
        flags.append("changed_amount")
    return flags


def apply_detector(run):
    """Recompute flags from transcripts and copy one clip per input per model."""
    LISTEN_DIR.mkdir(parents=True, exist_ok=True)
    for model in run["models"]:
        for case in model["cases"]:
            controls = {
                r["repeat"]: r for r in case["rows"]
                if r["variant"] == "control" and r.get("transcript") is not None
            }
            first_control = next(
                (r for r in case["rows"]
                 if r["variant"] == "control" and r.get("transcript") is not None),
                None,
            )
            for row in case["rows"]:
                row["flags"] = []
                row["flagged"] = False
                row["parse"] = None
                row["listen_copy"] = None
                if row.get("skipped"):
                    continue
                if row.get("transcript") is not None:
                    row["parse"] = parse_clean(row["transcript"])
                if row["variant"] == "written" and row["parse"] is not None:
                    ref = controls.get(row["repeat"]) or first_control
                    if ref is not None:
                        row["flags"] = compare_texts(ref["transcript"], row["transcript"],
                                                     case["id"])
                        row["flagged"] = bool(row["flags"])
                if row["repeat"] == 1 and row.get("audio_file"):
                    src = RAW_DIR / row["audio_file"]
                    variant = row["variant"]
                    dest = LISTEN_DIR / f"{model['key']}_{case['id']}_{variant}_r1.wav"
                    if src.is_file():
                        shutil.copyfile(src, dest)
                        row["listen_copy"] = f"data/raw/listen/fingerprint/{dest.name}"


def model_signature(model, case):
    """Return (flag set, got digits) for flagged written rows, or None."""
    flags = set()
    digits = set()
    for row in case["rows"]:
        if row.get("variant") != "written" or not row.get("flagged"):
            continue
        flags.update(row["flags"])
        digits.add((row.get("parse") or {}).get("digits", ""))
    if not flags:
        return None
    return (tuple(sorted(flags)), tuple(sorted(digits)))


def classify(run, case_id):
    sigs = []
    for model in run["models"]:
        case = next(c for c in model["cases"] if c["id"] == case_id)
        sigs.append(model_signature(model, case))
    if all(s is None for s in sigs):
        return GROUP_NONE
    if all(s is not None for s in sigs) and len(set(sigs)) == 1:
        return GROUP_SAME
    return GROUP_DIFF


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
        "# Fingerprint hunt: same numbers read by three models (suspect)",
        "",
        f"Run (UTC): {run['timestamp_utc']}. Models: {LATEST_PUBLIC}, bulbul:v4-flash and "
        f"bulbul:v3. Language: {LANGUAGE}.",
        f"Inputs: {len(CASES)} written number forms and one spelled-out control for each "
        f"({len(CASES) * 2} inputs). Repeats per input per model: {REPEATS}.",
        "",
        f"Status: the {len(EAR_HEARD)} written clips the user listened to (repeat 1) are confirmed "
        "by ear (see the listening note). All other clips are SUSPECT: no person has listened "
        "to them. A flag is a possible meaning change seen in the Saaras transcript, not a "
        "confirmed bug.",
        "",
        "## User listening note",
        "",
        "- The user listened to repeat 1 of these written clips in `data/raw/listen/fingerprint/` "
        "and heard:",
        "  - `.5 mg` (`r_0_5_mg`): latest \"पाँच मिलीग्राम\"; bulbul:v4-flash "
        "\"पाँच मिलीग्राम\"; bulbul:v3 \"पाँच मिलीग्राम\".",
        "  - `10-15 mg` (`r_10_15_mg`): bulbul:v3 \"दस से पंद्रह मिलीग्राम\".",
        "  - `2.5-5 ml` (`r_2_5_5_ml`): latest \"दो point पाँच ml\"; bulbul:v4-flash "
        "\"दो point पाँच five ml\"; bulbul:v3 \"दो दशमलव पाँच से पाँच ml\".",
        "  - `100-200 mg` (`r_100_200`): latest \"एक शून्य शून्य दो शून्य शून्य mg\"; "
        "bulbul:v3 \"एक सौ से दो सौ मिलीग्राम\".",
        "  - `1-0-1` (`r_1_0_1`): latest \"एक शून्य एक\".",
        "- These 10 clips are confirmed by ear. Every other clip (all repeat 2 and 3 clips "
        "and all controls) is a suspect: no person has listened to it.",
        "",
        "## Voices",
        "",
        "- latest (sarvam-latest-tts): `simran_hi_narration`",
        "- bulbul:v4-flash: `simran_hi_narration`",
        "- bulbul:v3: `priya` (public docs: bulbul:v3 uses short-name speakers; `priya` is a "
        "recommended Hindi female voice; v4 persona IDs are rejected on v3)",
        "",
        "## Method",
        "",
        "- Each case is a short Hindi sentence with one written number form and a control "
        "where the same number is spelled out in Hindi words.",
        f"- Each input runs {REPEATS} times on each model. Each clip: one REST TTS call, then "
        "one Saaras (saaras:v4, hi-IN, mode transcribe) call. All responses are cached by "
        "the full request and repeat number.",
        "- The detector parses the written-form transcript and the spelled-out control "
        "transcript of the same model and repeat with the shared number parser (digits, "
        "number words, decimal words, fractions, `सौ`/`हजार`/`लाख`). A range hyphen is "
        "treated as a separator, not a minus sign. Spoken `हाफ`/`हाफ़` counts as `आधा`, and "
        "`बाय` counts as a fraction separator. A two-digit year suffix (`2024-25`) and its "
        "full form (`2024-2025`) count as the same year range. A decimal range that "
        "collapses into one number (`2.5 से 5` -> `2.55`) is flagged because the number "
        "of number tokens drops. Flags: `lost_digit`, `changed_amount` (including the same "
        "digits grouped differently), `lost_decimal`, `lost_minus`.",
        "- Grouping for each written input across the three models (any flagged repeat "
        "counts for a model):",
        f"  - `{GROUP_SAME}`: all three models flag, with the same flags and same digits.",
        f"  - `{GROUP_DIFF}`: one or two models flag, or all three flag with different results.",
        f"  - `{GROUP_NONE}`: no model flags any repeat.",
        "- Warnings from the TTS response are recorded for every clip.",
        "- One repeat-1 clip per input per model (both written form and control) is copied "
        "to `data/raw/listen/fingerprint/`.",
        "",
        "## Summary by input",
        "",
        "| input | written form | control | grouping | models that flagged | flags seen | "
        "confirmed by ear (repeat 1 written) |",
        "|---|---|---|---|---|---|---|",
    ]
    for case in CASES:
        group = classify(run, case["id"])
        flagged_models = []
        flag_names = set()
        for model in run["models"]:
            entry = next(c for c in model["cases"] if c["id"] == case["id"])
            sig = model_signature(model, entry)
            if sig is not None:
                flagged_models.append(model["key"])
                flag_names.update(sig[0])
        ear_models = [m["key"] for m in run["models"] if (m["key"], case["id"]) in EAR_HEARD]
        lines.append(
            f"| {case['id']} | `{cell(case['written'])}` | `{cell(case['control'])}` | "
            f"**{group}** | {', '.join(flagged_models) or '(none)'} | "
            f"{', '.join(sorted(flag_names)) or '(none)'} | "
            f"{', '.join(ear_models) or '(none)'} |"
        )
    lines += [
        "",
        "## Summary by model",
        "",
        "| model | input | written-form clips flagged | flags seen | warnings (per clip) | "
        "confirmed by ear (repeat 1 written) |",
        "|---|---|---|---|---|---|",
    ]
    for model in run["models"]:
        for case in model["cases"]:
            rows = [r for r in case["rows"] if r.get("variant") == "written" and not r.get("skipped")]
            flagged = [r for r in rows if r.get("flagged")]
            flag_names = sorted({f for r in flagged for f in r["flags"]})
            if (model["key"], case["id"]) in EAR_HEARD:
                ear = f"1 of {len(rows)} (repeat 1: heard {EAR_HEARD[(model['key'], case['id'])]})"
            else:
                ear = "0 of " + str(len(rows))
            lines.append(
                f"| {model['label']} | {case['id']} | {len(flagged)} of {len(rows)} | "
                f"{', '.join(flag_names) or '(none)'} | {warning_counts(rows)} | {ear} |"
            )
    lines.append("")

    for model in run["models"]:
        lines += [
            f"## {model['label']} ({model['speaker']})",
            "",
        ]
        for case in model["cases"]:
            lines += [
                f"### {case['id']} ({case['note']})",
                "",
                f"Written: `{case['written']}` ({len(case['written'])} chars). "
                f"Control: `{case['control']}` ({len(case['control'])} chars).",
                "",
                "| variant | repeat | input | transcript | digits got | flags | ear check | "
                "warnings | TTS request_id | STT request_id | audio | copied to |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|",
            ]
            for row in case["rows"]:
                if row.get("skipped"):
                    lines.append(
                        f"| {row['variant']} | {row['repeat']} | `{cell(row['input'])}` | "
                        "skipped | - | - | - | - | - | - | - | - |"
                    )
                    continue
                warns = f"`{json.dumps(row.get('warnings'), ensure_ascii=False)}`"
                if row.get("status_code") != 200 or row.get("transcript") is None:
                    stt = row.get("stt") or {}
                    stt_id = stt.get("request_id") or (
                        f"error: {stt.get('error')}" if "error" in stt else "-"
                    )
                    lines.append(
                        f"| {row['variant']} | {row['repeat']} | `{cell(row['input'])}` | "
                        f"no transcript (HTTP {row.get('status_code')}: {cell(row.get('error'))}) | "
                        f"- | - | not listened (suspect) | {warns} | {row.get('request_id') or '-'} | "
                        f"{cell(stt_id)} | - | - |"
                    )
                    continue
                p = row["parse"] or {"digits": ""}
                stt = row.get("stt") or {}
                stt_id = stt.get("request_id") or ("error" if "error" in stt else "-")
                audio = f"`data/raw/{row['audio_file']}`" if row.get("audio_file") else "-"
                copied = f"`{row['listen_copy']}`" if row.get("listen_copy") else "-"
                if row["variant"] == "control":
                    flags = "control (reference)"
                else:
                    flags = ", ".join(row["flags"]) or "(none)"
                ear = ear_cell(model["key"], case["id"], row["variant"], row["repeat"])
                lines.append(
                    f"| {row['variant']} | {row['repeat']} | `{cell(row['input'])}` | "
                    f"`{cell(row['transcript'])}` | `{cell(p['digits'] or '(none)')}` | "
                    f"{flags} | {ear} | {warns} | {row.get('request_id') or '-'} | {stt_id} | "
                    f"{audio} | {copied} |"
                )
            lines.append("")

    lines += [
        "## Calls and credits",
        "",
        f"- New TTS calls this run: {calls.get('tts', 0)}. TTS input chars: {calls.get('chars', 0)}. "
        f"Cached TTS calls reused: {calls.get('cached', 0)}.",
        f"- Saaras calls: one per transcribed clip, up to {len(CASES) * 2 * REPEATS * len(MODELS)}.",
        "- Estimated credits: TTS ₹2.00 per 1,000 chars for bulbul:v4-flash and "
        "₹3.00 per 1,000 chars for bulbul:v3 (public pay-as-you-go prices). The latest model "
        "was estimated at the v4 Flash rate because its public rate is not listed. Saaras "
        "was estimated at ₹0.49 per minute and 5 s per clip. Actual billing was not checked.",
        "",
        "## Open questions",
        "",
        f"- The {len(EAR_HEARD)} repeat-1 written clips in the listening note are confirmed by ear; "
        "every other clip is a suspect (no person listened to it).",
        "- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; a "
        "flag is a possible meaning change in the transcript, not proof that the audio changed meaning.",
        "- The shared parser knows number words 0-20, tens, hundred/thousand/lakh, `आधा`, and "
        "common decimal words. Compound Hindi number words (for example `चौबीस`, `पच्चीस`) "
        "may not parse; if Saaras writes them as digits, the comparison still works.",
        "- The three models use different voices (Simran on the latest model and v4 Flash, "
        "Priya on v3), so voice differences are part of the comparison.",
        "- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Compare number reading across three TTS models.")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--stamp", default=None, help="Rewrite findings from a saved run JSON (no API calls).")
    args = parser.parse_args()

    env_model_id = os.environ.get("TTS_MODEL_ID")
    if args.stamp:
        raw_path = RAW_DIR / f"fingerprint_run_{args.stamp}.json"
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
        "language_code": LANGUAGE,
        "repeats": REPEATS,
        "models": [],
        "calls": calls,
    }

    index = 0
    for entry in MODELS:
        actual_model = model_id if entry["key"] == "latest" else entry["model"]
        print(f"\n== Model: {entry['label']} ({entry['speaker']}) ==")
        model_entry = {
            "key": entry["key"],
            "label": entry["label"],
            "model": entry["public_model"],
            "speaker": entry["speaker"],
            "cases": [],
        }
        for case in CASES:
            rows = []
            print(f"\n-- {case['id']} ({case['note']}): {case['written']} --")
            for variant in ("written", "control"):
                for repeat in range(1, REPEATS + 1):
                    index += 1
                    row = measure_row(index, entry, actual_model, case, variant, repeat,
                                      stamp, model_id, api_key, calls)
                    rows.append(row)
                    if row.get("skipped"):
                        print(f"  {variant} r{repeat}: skipped ({row['skipped']})")
                    else:
                        print(
                            f"  {variant} r{repeat}: status={row['status_code']} "
                            f"warnings={row['warnings']} transcript={row['transcript']}"
                        )
                    if (entry["key"] == "v3" and case["id"] == CASES[0]["id"]
                            and variant == "written" and repeat == 1
                            and row.get("status_code") != 200):
                        print(f"\n{entry['label']} rejected the first request.")
                        print(f"Status: {row.get('status_code')}")
                        print(f"Error: {row.get('error')}")
                        print("Stopped before sending more calls. No findings written.")
                        return 1
            model_entry["cases"].append({
                "id": case["id"],
                "note": case["note"],
                "written": case["written"],
                "control": case["control"],
                "rows": rows,
            })
        run["models"].append(model_entry)

    write_findings(run, model_id)
    print(f"\nNew TTS calls: {calls['tts']}, TTS input chars: {calls['chars']}, cached: {calls['cached']}")
    print("Groupings:")
    for case in CASES:
        print(f"  {case['id']}: {classify(run, case['id'])}")
    raw_path = RAW_DIR / f"fingerprint_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    print(f"Run data: {raw_path}")
    print(f"Findings saved to: {FINDINGS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
