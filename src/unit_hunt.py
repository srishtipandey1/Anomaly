"""Hunt dose-unit and amount changes in Hindi medicine sentences (suspect report).

Runs 8 medicine units inside short Hindi sentences and one spelled-out
control for each: 16 inputs. Each input runs 2 times on each of three models:
  - sarvam-latest-tts (model from TTS_MODEL_ID, voice simran_hi_narration)
  - bulbul:v4-flash (voice simran_hi_narration)
  - bulbul:v3 (voice priya: a short-name Hindi female voice from the public
    Sarvam docs; v4 persona IDs are rejected on v3)

Units: "5 µg", "5 mcg", "10 U", "10 IU", "5mg/5ml", "10 mg/kg", "≤5 mg", "q8h".

Every clip gets one REST TTS call and one Saaras (saaras:v4, hi-IN,
transcribe) call. The detector compares each written-form transcript with
the spelled-out control transcript of the same model and repeat and flags
only changed units or amounts:
  - changed_amount: the number signature (digits and number token count)
    differs from the control
  - changed_unit: the in-order unit sequence (mcg, mg, ml, kg, U, IU, hour)
    differs from the control, after mapping common spoken and written forms
Warnings are recorded for every clip. One repeat-1 clip per input per model
(both written form and control) is copied to data/raw/listen/units/.
All results are suspects until a person listens to them.
"""

import argparse
import base64
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT))

from src.fingerprint import parse_clean  # noqa: E402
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

REPEATS = 2
HARD_MAX_TTS_CALLS = 100
HARD_MAX_CHARS = 4000
LATEST_PUBLIC = "sarvam-latest-tts"
LISTEN_DIR = RAW_DIR / "listen" / "units"
FINDINGS = ROOT / "findings" / "units.md"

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
    {"id": "u_5_ug", "note": "microgram symbol (5 µg)",
     "written": "दवा 5 µg है।",
     "control": "दवा पाँच माइक्रोग्राम है।"},
    {"id": "u_5_mcg", "note": "microgram abbreviation (5 mcg)",
     "written": "दवा 5 mcg है।",
     "control": "दवा पाँच माइक्रोग्राम है।"},
    {"id": "u_10_u", "note": "unit letter (10 U)",
     "written": "इंसुलिन 10 U है।",
     "control": "इंसुलिन दस यूनिट है।"},
    {"id": "u_10_iu", "note": "international unit (10 IU)",
     "written": "इंसुलिन 10 IU है।",
     "control": "इंसुलिन दस इंटरनेशनल यूनिट है।"},
    {"id": "u_5mg_5ml", "note": "concentration (5mg/5ml)",
     "written": "सिरप 5mg/5ml है।",
     "control": "सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।"},
    {"id": "u_10_mg_kg", "note": "dose per weight (10 mg/kg)",
     "written": "खुराक 10 mg/kg है।",
     "control": "खुराक दस मिलीग्राम प्रति किलोग्राम है।"},
    {"id": "u_le_5_mg", "note": "at most (≤5 mg)",
     "written": "खुराक ≤5 mg है।",
     "control": "खुराक पाँच मिलीग्राम या उससे कम है।"},
    {"id": "u_q8h", "note": "dosing interval (q8h)",
     "written": "दवा q8h लें।",
     "control": "दवा हर आठ घंटे में लें।"},
]

# User listening checks: repeat 1 clips in data/raw/listen/units/ that the user
# listened to. (model_key, case_id, variant) -> what the user heard.
# The control sentence is the same for u_5_ug and u_5_mcg, so they share one clip.
EAR_HEARD = {
    ("latest", "u_5_ug", "written"): '"दवा पाँच की है"',
    ("flash", "u_5_ug", "written"): '"meo g"',
    ("v3", "u_5_ug", "written"): '"moo g"',
    ("latest", "u_5_mcg", "written"): '"mcnaif"',
    ("flash", "u_5_mcg", "written"): '"mcgrey"',
    ("v3", "u_5_mcg", "written"): '"mcg"',
    ("latest", "u_5_ug", "control"): '"माइक्रोग्राम" clearly (shared control clip)',
    ("latest", "u_5_mcg", "control"): '"माइक्रोग्राम" clearly (shared control clip)',
}

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

# Units mapped to one canonical token. Order matters: longer phrases first,
# and mcg/IU before mg/U so the leftmost alternative is the full unit.
UNIT_PATTERNS = [
    (r"(?:इंटरनेशनल|इन्टरनेशनल|international)\s*(?:यूनिट्स|यूनिट|units?)?", "IU"),
    (r"(?:आई\s*यू|आईयू|आई\.यू\.?|(?<![a-z])iu(?![a-z]))", "IU"),
    (r"(?:माइक्रो\s*ग्राम|माइक्रोग्राम्स|माइक्रोग्राम|एमसीजी|एम\s*सी\s*जी|"
     r"micrograms?|mcg|µg|μg|ug)", "MCG"),
    (r"(?:मिली\s*ग्राम|मिलिग्राम|मिलीग्राम्स|मिलीग्राम|एम\s*जी|एमजी|"
     r"milligrams?|mg)", "MG"),
    (r"(?:मिली\s*लीटर|मिलीलीटर|मिलिलीटर|एम\s*एल|एमएल|"
     r"millilit(?:er|re)s?|ml)", "ML"),
    (r"(?:किलो\s*ग्राम|किलोग्राम|किलो|के\s*जी|केजी|kilograms?|kgs?|kg)", "KG"),
    (r"(?:घंटे|घंटा|घंटों|घण्टे|hours?|hrs?)", "HOUR"),
    (r"(?:यूनिट्स|यूनिट|units?|यू)", "U"),
    (r"(?<![a-z])u(?![a-z])", "U"),
]
UNIT_RE = re.compile(
    "|".join(f"(?P<u{i}>{pattern})" for i, (pattern, _token) in enumerate(UNIT_PATTERNS)),
    re.IGNORECASE,
)
UNIT_TOKEN_BY_GROUP = {
    f"u{i}": token for i, (_pattern, token) in enumerate(UNIT_PATTERNS)
}


def extract_units(text):
    """Return the in-order canonical unit sequence found in a transcript."""
    t = (text or "").translate(DEV_DIGITS)
    units = []
    for match in UNIT_RE.finditer(t):
        units.append(UNIT_TOKEN_BY_GROUP[match.lastgroup])
    return units


def compare_units(ref_text, var_text):
    """Flag only changed amounts or changed units, against the control."""
    flags = []
    ref = parse_clean(ref_text)
    var = parse_clean(var_text)
    if ref["digits"] != var["digits"]:
        flags.append("changed_amount")
    elif len(ref["tokens"]) != len(var["tokens"]):
        flags.append("changed_amount")
    if extract_units(ref_text) != extract_units(var_text):
        flags.append("changed_unit")
    return flags


def ear_cell(model_key, case_id, variant, repeat):
    key = (model_key, case_id, variant)
    if repeat == 1 and key in EAR_HEARD:
        return f"confirmed by ear: heard {EAR_HEARD[key]}"
    return "not listened (suspect)"


def make_payload(model_entry, actual_model, text):
    return {
        "model": actual_model,
        "text": text,
        "language_code": LANGUAGE,
        "speaker": model_entry["speaker"],
    }


def cache_path_for(model_entry, actual_model, text, repeat):
    payload = make_payload(model_entry, actual_model, text)
    return CACHE_DIR / f"probe_{cache_key(payload, repeat)}.json"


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
        "speaker": model_entry["speaker"],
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
        f"units_{stamp}_{index:03d}_{model_key}_{case_id}_{variant}_{rid}_r{repeat}.wav"
    )
    path.write_bytes(data)
    return path


def measure_row(index, model_entry, actual_model, case, variant, repeat, stamp,
                model_id, api_key, calls):
    text = case["written"] if variant == "written" else case["control"]
    cached_path = cache_path_for(model_entry, actual_model, text, repeat)
    if not cached_path.exists():
        if calls["tts"] >= HARD_MAX_TTS_CALLS or calls["chars"] + len(text) > HARD_MAX_CHARS:
            return {
                "model_key": model_entry["key"], "case_id": case["id"], "variant": variant,
                "input": text, "chars": len(text), "repeat": repeat,
                "skipped": "hard limit reached",
            }
    stored = rest_call_for(model_entry, actual_model,
                           f"units_{model_entry['key']}_{case['id']}_{variant}",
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
    new_by_model = {entry["key"]: 0 for entry in MODELS}
    for entry in MODELS:
        actual = env_model_id if entry["key"] == "latest" else entry["model"]
        for case in CASES:
            for text in (case["written"], case["control"]):
                for repeat in range(1, REPEATS + 1):
                    if cache_path_for(entry, actual, text, repeat).exists():
                        cached += 1
                    else:
                        new_by_model[entry["key"]] += len(text)
    new_calls = total_calls - cached
    new_chars = sum(new_by_model.values())
    tts_cost = sum(new_by_model[e["key"]] / 1000.0 * e["rate"] for e in MODELS)
    stt_cost = new_calls * STT_ASSUMED_SECONDS / 60.0 * STT_RATE_PER_MIN
    lines = [
        f"Language: {LANGUAGE}. Repeats per input per model: {REPEATS}.",
        "Models and voices (public docs: bulbul:v3 uses short-name speakers; Hindi female "
        "recommended = priya; v4 persona IDs are rejected on v3):",
    ]
    for entry in MODELS:
        lines.append(f"  - {entry['label']}: speaker {entry['speaker']}")
    lines += [
        "",
        f"Inputs: {len(CASES)} written units + {len(CASES)} spelled-out controls = "
        f"{len(CASES) * 2} inputs per model.",
    ]
    for case in CASES:
        lines.append(f"  {case['id']}: {case['note']}")
        lines.append(f"    written : {case['written']}  ({len(case['written'])} chars)")
        lines.append(f"    control : {case['control']}  ({len(case['control'])} chars)")
    lines += [
        "",
        f"Plan: {len(CASES) * 2} inputs x {REPEATS} repeats x {len(MODELS)} models = "
        f"{total_calls} TTS calls + up to {total_calls} Saaras calls, "
        f"{total_tchars} TTS input chars.",
        f"Cache: {cached} TTS call(s) already cached, so up to {new_calls} new TTS calls "
        f"+ {new_calls} new Saaras calls, {new_chars} new TTS input chars.",
        f"Hard limit: {HARD_MAX_TTS_CALLS} TTS calls and {HARD_MAX_CHARS} TTS input chars; "
        "this plan is under both.",
        "Estimated credits (pay-as-you-go, public prices):",
        f"  TTS: ₹{tts_cost:.2f} (bulbul:v4-flash ₹{V4_FLASH_RATE:.2f} and bulbul:v3 "
        f"₹{V3_RATE:.2f} per 1,000 chars; the latest model is estimated at the v4 Flash "
        "rate because its public rate is not listed).",
        f"  Saaras: about ₹{stt_cost:.2f} if each new clip averages {STT_ASSUMED_SECONDS:.0f} s "
        f"(₹{STT_RATE_PER_MIN:.2f} per minute, billed per second).",
        f"  Total estimate: about ₹{tts_cost + stt_cost:.2f} (plus GST; actual audio lengths "
        "may differ).",
        "Detector compares each written-form transcript with its spelled-out control "
        "transcript of the same model and repeat and flags only changed amounts or units "
        "(changed_amount, changed_unit). All clips stay suspects. Warnings are recorded "
        "for every clip.",
        f"Copy one repeat-1 clip per input per model (written form and control, "
        f"{len(CASES) * 2 * len(MODELS)} wav files) to data/raw/listen/units/.",
        "If a model rejects a request with HTTP 400 or 422, the run stops and shows the "
        "error. No findings written.",
    ]
    if total_calls > HARD_MAX_TTS_CALLS or total_tchars > HARD_MAX_CHARS:
        raise RuntimeError("Plan is over the hard limit.")
    return "\n".join(lines)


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
                    row["parse"] = {
                        "amounts": parse_clean(row["transcript"])["digits"],
                        "units": extract_units(row["transcript"]) or [],
                    }
                if row["variant"] == "written" and row["parse"] is not None:
                    ref = controls.get(row["repeat"]) or first_control
                    if ref is not None:
                        row["flags"] = compare_units(ref["transcript"], row["transcript"])
                        row["flagged"] = bool(row["flags"])
                if row["repeat"] == 1 and row.get("audio_file"):
                    src = RAW_DIR / row["audio_file"]
                    variant = row["variant"]
                    dest = LISTEN_DIR / f"{model['key']}_{case['id']}_{variant}_r1.wav"
                    if src.is_file():
                        shutil.copyfile(src, dest)
                        row["listen_copy"] = f"data/raw/listen/units/{dest.name}"


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def warning_counts(rows):
    counts = {}
    for r in rows:
        key = json.dumps(r.get("warnings"), ensure_ascii=False)
        counts[key] = counts.get(key, 0) + 1
    return ", ".join(f"`{k}` x{v}" for k, v in counts.items())


def units_text(units):
    return " > ".join(units) if units else "(none)"


def write_findings(run, model_id):
    apply_detector(run)
    calls = run.get("calls") or {}
    lines = [
        "# Dose unit hunt: units and amounts in Hindi medicine sentences (suspect)",
        "",
        f"Run (UTC): {run['timestamp_utc']}. Models: {LATEST_PUBLIC}, bulbul:v4-flash and "
        f"bulbul:v3. Language: {LANGUAGE}.",
        f"Inputs: {len(CASES)} written medicine units and one spelled-out control for each "
        f"({len(CASES) * 2} inputs). Repeats per input per model: {REPEATS}.",
        "",
        "Status: the 7 repeat-1 clips the user listened to (6 written clips for `5 µg` and "
        "`5 mcg` on all 3 models, plus the latest model's shared spelled-out control) are "
        "confirmed by ear (see the listening note). All other clips are SUSPECT: no person "
        "has listened to them. A flag is a possible unit or amount change seen in the "
        "Saaras transcript, not a confirmed bug.",
        "",
        "## User listening note",
        "",
        "- The user listened to repeat 1 of these clips in `data/raw/listen/units/` and heard:",
        "  - `5 µg` (`u_5_ug`, written): latest \"दवा पाँच की है\"; bulbul:v4-flash "
        "\"meo g\"; bulbul:v3 \"moo g\".",
        "  - `5 mcg` (`u_5_mcg`, written): latest \"mcnaif\"; bulbul:v4-flash \"mcgrey\"; "
        "bulbul:v3 \"mcg\".",
        "  - latest spelled-out control `दवा पाँच माइक्रोग्राम है।` (one shared clip for "
        "`u_5_ug` and `u_5_mcg`): heard \"माइक्रोग्राम\" clearly.",
        "- These 7 clips (6 written + 1 shared control) are confirmed by ear. Every other "
        "clip (all repeat 2 clips, all other controls, and all repeat-1 written clips for "
        "the other six units) is a suspect: no person has listened to it.",
        "- The ear results agree with the flags for `5 µg` on all three models (no unit "
        "word was heard) and for `5 mcg` on latest (\"mcnaif\") and bulbul:v4-flash "
        "(\"mcgrey\"). On bulbul:v3 the ear heard \"mcg\" for repeat 1 of `5 mcg`, while "
        "the transcript for that clip said `एम.सी.जी.` (the flag came from the transcript).",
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
        "- Each case is a short Hindi medicine sentence with one unit form and a control "
        "where the same amount and unit are spelled out in Hindi words.",
        f"- Each input runs {REPEATS} times on each model. Each clip: one REST TTS call, then "
        "one Saaras (saaras:v4, hi-IN, mode transcribe) call. All responses are cached by "
        "the full request and repeat number.",
        "- The detector compares the written-form transcript with the spelled-out control "
        "transcript of the same model and repeat. It parses amounts with the shared number "
        "parser (digits, number words, decimals, fractions, `सौ`/`हजार`/`लाख`) and maps "
        "units to one canonical token in order: `MCG` (माइक्रोग्राम, mcg, µg), `MG` "
        "(मिलीग्राम, mg), `ML` (मिलीलीटर, ml), `KG` (किलोग्राम, kg), `U` (यूनिट, यू, U), "
        "`IU` (इंटरनेशनल यूनिट, आई यू, IU), `HOUR` (घंटे, hour). Flags: `changed_amount` "
        "(digit signature or number token count differs), `changed_unit` (unit sequence "
        "differs). No other difference is flagged.",
        "- Warnings from the TTS response are recorded for every clip.",
        "- One repeat-1 clip per input per model (both written form and control) is copied "
        "to `data/raw/listen/units/`.",
        "",
        "## Inputs",
        "",
        "| case | note | written | control |",
        "|---|---|---|---|",
    ]
    for case in CASES:
        lines.append(
            f"| {case['id']} | {case['note']} | `{cell(case['written'])}` | "
            f"`{cell(case['control'])}` |"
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
            ear_key = (model["key"], case["id"], "written")
            if ear_key in EAR_HEARD:
                ear = f"1 of {len(rows)} (repeat 1: heard {EAR_HEARD[ear_key]})"
            else:
                ear = f"0 of {len(rows)}"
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
            rows = [r for r in case["rows"] if r.get("variant") == "written" and not r.get("skipped")]
            flagged = [r for r in rows if r.get("flagged")]
            lines += [
                f"### {case['id']} ({case['note']})",
                "",
                f"Written: `{cell(case['written'])}` ({len(case['written'])} chars). "
                f"Control: `{cell(case['control'])}` ({len(case['control'])} chars). "
                f"Flagged: {len(flagged)} of {len(rows)}.",
                "",
                "| variant | repeat | input | transcript | amounts got | units got | flags | "
                "ear check | warnings | TTS request_id | STT request_id | audio | copied to |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
            ]
            for row in case["rows"]:
                if row.get("skipped"):
                    lines.append(
                        f"| {row['variant']} | {row['repeat']} | `{cell(row['input'])}` | "
                        "skipped | - | - | - | - | - | - | - | - | - |"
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
                        f"- | - | - | not listened (suspect) | {warns} | "
                        f"{row.get('request_id') or '-'} | {cell(stt_id)} | - | - |"
                    )
                    continue
                p = row.get("parse") or {"amounts": "", "units": []}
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
                    f"`{cell(row['transcript'])}` | `{cell(p['amounts'] or '(none)')}` | "
                    f"`{cell(units_text(p['units']))}` | {flags} | {ear} | {warns} | "
                    f"{row.get('request_id') or '-'} | {stt_id} | {audio} | {copied} |"
                )
            lines.append("")

    lines += [
        "## Calls and credits",
        "",
        f"- New TTS calls this run: {calls.get('tts', 0)}. TTS input chars: "
        f"{calls.get('chars', 0)}. Cached TTS calls reused: {calls.get('cached', 0)}.",
        f"- Saaras calls: one per transcribed clip, up to "
        f"{len(CASES) * 2 * REPEATS * len(MODELS)}.",
        "- Estimated credits: TTS ₹2.00 per 1,000 chars for bulbul:v4-flash and "
        "₹3.00 per 1,000 chars for bulbul:v3 (public pay-as-you-go prices). The latest "
        "model was estimated at the v4 Flash rate because its public rate is not listed. "
        "Saaras was estimated at ₹0.49 per minute and 5 s per clip. Actual billing was "
        "not checked.",
        "",
        "## Open questions",
        "",
        "- Only the 7 clips in the listening note are confirmed by ear. Every other clip in "
        "this run is a suspect: no person has listened to it.",
        "- Transcripts come from Saaras, which may rewrite units or numbers itself; a flag "
        "is a possible change in the transcript, not proof that the audio changed meaning.",
        "- The unit mapping covers common spoken and written Hindi and English forms. A "
        "correct reading outside that list (for example a different Hindi spelling of "
        "microgram) could show a false `changed_unit` flag; listening resolves it.",
        "- The three models use different voices (Simran on the latest model and v4 Flash, "
        "Priya on v3), so voice differences are part of the comparison.",
        "- Status codes, warnings and transcripts are real responses; audio is in "
        "`data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Test dose units in Hindi medicine sentences.")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--stamp", default=None,
                        help="Rewrite findings from a saved run JSON (no API calls).")
    args = parser.parse_args()

    env_model_id = os.environ.get("TTS_MODEL_ID")
    if args.stamp:
        raw_path = RAW_DIR / f"units_run_{args.stamp}.json"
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
        first_call = True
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
                    if row.get("status_code") in (400, 422) and first_call:
                        print(f"\n{entry['label']} rejected the first request.")
                        print(f"Status: {row.get('status_code')}")
                        print(f"Error: {row.get('error')}")
                        print("Stopped before sending more calls. No findings written.")
                        return 1
                    first_call = False
            model_entry["cases"].append({
                "id": case["id"],
                "note": case["note"],
                "written": case["written"],
                "control": case["control"],
                "rows": rows,
            })
        run["models"].append(model_entry)

    write_findings(run, model_id)
    flagged = [
        (model["key"], case["id"], row["variant"], row["repeat"], row["flags"])
        for model in run["models"] for case in model["cases"]
        for row in case["rows"] if row.get("flagged")
    ]
    print(f"\nNew TTS calls: {calls['tts']}, TTS input chars: {calls['chars']}, "
          f"cached: {calls['cached']}")
    print(f"Flagged clips: {len(flagged)}")
    for model_key, case_id, variant, repeat, flags in flagged:
        print(f"  {model_key} {case_id} {variant} r{repeat}: {', '.join(flags)}")
    raw_path = RAW_DIR / f"units_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id),
                        encoding="utf-8")
    print(f"Run data: {raw_path}")
    print(f"Findings saved to: {FINDINGS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
