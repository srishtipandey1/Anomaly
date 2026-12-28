"""Check whether the Hindi voice changes how numbers are read (suspect report).

Uses the same three Hindi sentences as the model comparison:
  - r_10_15_mg:  दवा 10-15 mg है।
  - r_100_200:   खुराक 100-200 mg है।
  - r_0_5_mg:    दवा .5 mg है।

Each sentence runs on three models with three Hindi voices each:
  - sarvam-latest-tts (model from TTS_MODEL_ID):
      simran_hi_narration, anand_hi_documentary, sanchita_hi_romantic
      (private TTS notes list these as Hindi voices)
  - bulbul:v4-flash:
      simran_hi_narration, ritu_hi_customer, aparna_hi_customer
      (public docs: persona IDs <name>_<language>_<style>; ritu_hi_customer and
      aparna_hi_customer are listed Hindi personas)
  - bulbul:v3:
      priya, shubh, suhani
      (public docs: short names; all three recommended for Hindi)

Each input runs 2 times per model per voice. Every clip gets one REST TTS call
and one Saaras (saaras:v4, hi-IN, transcribe) call. Cache is reused by the
full request and repeat number, so the matching voice from the earlier
fingerprint run reuses its saved clips.

The detector parses each transcript and compares it with the spelled-out
control sentence from the model comparison (fixture text, no TTS call needed).
Flags: lost_minus, lost_decimal, lost_digit, changed_amount. Warnings are
recorded for every clip. One repeat-1 clip per input, model and voice is
copied to data/raw/listen/voices/. All results are suspects until a person
listens.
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

from src.fingerprint import CASES as FINGERPRINT_CASES  # noqa: E402
from src.fingerprint import compare_texts, parse_clean  # noqa: E402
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
HARD_MAX_TTS_CALLS = 60
HARD_MAX_CHARS = 1200
LATEST_PUBLIC = "sarvam-latest-tts"
FINDINGS = ROOT / "findings" / "voices.md"
LISTEN_DIR = RAW_DIR / "listen" / "voices"

# User listening checks: repeat 1 of the 10-15 mg clips for all 9 model/voice
# pairs in data/raw/listen/voices/ was listened to.
# (model_key, voice, case_id) -> what the user heard.
EAR_HEARD = {
    ("latest", "simran_hi_narration", "r_10_15_mg"): '"एक शून्य एक पाँच mg"',
    ("latest", "anand_hi_documentary", "r_10_15_mg"): '"एक शून्य एक पाँच mg"',
    ("latest", "sanchita_hi_romantic", "r_10_15_mg"): '"एक शून्य एक पाँच mg"',
    ("flash", "simran_hi_narration", "r_10_15_mg"): '"एक शून्य एक पाँच mg"',
    ("flash", "ritu_hi_customer", "r_10_15_mg"): '"एक शून्य एक पाँच mg"',
    ("flash", "aparna_hi_customer", "r_10_15_mg"): '"एक शून्य एक पाँच mg"',
    ("v3", "priya", "r_10_15_mg"): '"दस से पंद्रह मिलीग्राम"',
    ("v3", "shubh", "r_10_15_mg"): '"दस से पंद्रह मिलीग्राम"',
    ("v3", "suhani", "r_10_15_mg"): '"दस से पंद्रह मिलीग्राम"',
}


def ear_cell(model_key, voice, case_id, repeat):
    if repeat == 1 and (model_key, voice, case_id) in EAR_HEARD:
        return f"confirmed by ear: heard {EAR_HEARD[(model_key, voice, case_id)]}"
    return "not listened (suspect)"

# Public pay-as-you-go rates (₹ per 1,000 TTS characters; STT ₹0.49/min).
# The latest model's public rate is not listed, so the v4 Flash rate is used
# as an estimate and flagged as such in the plan.
V4_FLASH_RATE = 2.00
V3_RATE = 3.00
STT_RATE_PER_MIN = 0.49
STT_ASSUMED_SECONDS = 5.0

CASES = [c for c in FINGERPRINT_CASES if c["id"] in ("r_10_15_mg", "r_100_200", "r_0_5_mg")]

MODELS = [
    {
        "key": "latest",
        "label": f"latest ({LATEST_PUBLIC})",
        "model": None,  # filled from TTS_MODEL_ID
        "public_model": LATEST_PUBLIC,
        "rate": V4_FLASH_RATE,
        "voices": [
            ("simran_hi_narration", "private TTS notes: default Hindi voice"),
            ("anand_hi_documentary", "private TTS notes: Hindi voice"),
            ("sanchita_hi_romantic", "private TTS notes: Hindi voice"),
        ],
    },
    {
        "key": "flash",
        "label": "bulbul:v4-flash",
        "model": "bulbul:v4-flash",
        "public_model": "bulbul:v4-flash",
        "rate": V4_FLASH_RATE,
        "voices": [
            ("simran_hi_narration", "public docs: Hindi persona; used in the earlier run"),
            ("ritu_hi_customer", "public docs: Hindi persona example"),
            ("aparna_hi_customer", "public docs: recommended Hindi persona"),
        ],
    },
    {
        "key": "v3",
        "label": "bulbul:v3",
        "model": "bulbul:v3",
        "public_model": "bulbul:v3",
        "rate": V3_RATE,
        "voices": [
            ("priya", "public docs: recommended Hindi female voice"),
            ("shubh", "public docs: default voice, recommended Hindi male voice"),
            ("suhani", "public docs: recommended Hindi female voice"),
        ],
    },
]


def make_payload(model, voice, text):
    return {
        "model": model,
        "text": text,
        "language_code": LANGUAGE,
        "speaker": voice,
    }


def cache_path_for(model, voice, text, repeat):
    return CACHE_DIR / f"probe_{cache_key(make_payload(model, voice, text), repeat)}.json"


def plan_counts(env_model_id):
    total_calls = len(CASES) * REPEATS * sum(len(m["voices"]) for m in MODELS)
    cached = 0
    total_chars = 0
    new_chars_by_model = {m["key"]: 0 for m in MODELS}
    for entry in MODELS:
        actual = env_model_id if entry["key"] == "latest" else entry["model"]
        for voice, _note in entry["voices"]:
            for case in CASES:
                text = case["written"]
                for repeat in range(1, REPEATS + 1):
                    total_chars += len(text)
                    if cache_path_for(actual, voice, text, repeat).exists():
                        cached += 1
                    else:
                        new_chars_by_model[entry["key"]] += len(text)
    new_calls = total_calls - cached
    new_chars = sum(new_chars_by_model.values())
    return total_calls, cached, new_calls, total_chars, new_chars, new_chars_by_model


def plan_text():
    env_model_id, _ = env_values()
    total_calls, cached, new_calls, total_chars, new_chars, new_by_model = plan_counts(env_model_id)
    tts_cost = sum(
        new_by_model[m["key"]] / 1000.0 * m["rate"] for m in MODELS
    )
    stt_cost = new_calls * STT_ASSUMED_SECONDS / 60.0 * STT_RATE_PER_MIN
    lines = [
        f"Language: {LANGUAGE}. Repeats per input per model per voice: {REPEATS}.",
        "Models and Hindi voices (3 per model):",
    ]
    for entry in MODELS:
        lines.append(f"  - {entry['label']}:")
        for voice, note in entry["voices"]:
            lines.append(f"      {voice} ({note})")
    lines += [
        "",
        "Inputs (same Hindi sentences as the model comparison, written form only):",
    ]
    for case in CASES:
        lines.append(f"  {case['id']}: `{case['written']}` ({len(case['written'])} chars)")
        lines.append(f"    control (fixture text, no TTS call): `{case['control']}`")
    lines += [
        "",
        f"Plan: {len(CASES)} inputs x {REPEATS} repeats x "
        f"{sum(len(m['voices']) for m in MODELS)} model/voice pairs = "
        f"{total_calls} TTS calls + up to {total_calls} Saaras calls.",
        f"Characters: {total_chars} TTS input chars for the full plan.",
        f"Cache: {cached} TTS call(s) already cached, so up to {new_calls} new TTS calls "
        f"+ {new_calls} new Saaras calls, {new_chars} new TTS input chars.",
        f"Hard limit: {HARD_MAX_TTS_CALLS} TTS calls and {HARD_MAX_CHARS} TTS input chars; "
        "this plan is under both.",
        "Estimated credits (pay-as-you-go, public prices):",
        f"  TTS: ₹{tts_cost:.2f} for the new calls (bulbul:v4-flash ₹{V4_FLASH_RATE:.2f} "
        f"and bulbul:v3 ₹{V3_RATE:.2f} per 1,000 chars; the latest model is estimated at "
        "the v4 Flash rate because its public rate is not listed).",
        f"  Saaras: about ₹{stt_cost:.2f} if each new clip averages "
        f"{STT_ASSUMED_SECONDS:.0f} s (₹{STT_RATE_PER_MIN:.2f} per minute, billed per second).",
        f"  Total estimate: about ₹{tts_cost + stt_cost:.2f} (plus GST; actual audio lengths "
        "may differ).",
        "Detector compares each transcript with the spelled-out control sentence using "
        "the shared parser (flags: lost_minus, lost_decimal, lost_digit, changed_amount). "
        "All clips stay suspects. Warnings are recorded for every clip.",
        f"Copy one repeat-1 clip per input, model and voice ({len(CASES) * 3 * len(MODELS)} "
        "wav files) to data/raw/listen/voices/.",
        "If any voice returns HTTP 400, the run stops and shows the error. No findings written.",
    ]
    if total_calls > HARD_MAX_TTS_CALLS or total_chars > HARD_MAX_CHARS:
        raise RuntimeError("Plan is over the hard limit.")
    return "\n".join(lines)


def rest_call_for(entry, actual_model, voice, label, text, repeat, model_id, api_key):
    payload = make_payload(actual_model, voice, text)
    cache_path = cache_path_for(actual_model, voice, text, repeat)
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
        "model": entry["public_model"],
        "speaker": voice,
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


def save_audio(stored, stamp, index, model_key, voice, case_id, repeat):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    path = RAW_DIR / (
        f"voices_{stamp}_{index:03d}_{model_key}_{voice}_{case_id}_{rid}_r{repeat}.wav"
    )
    path.write_bytes(data)
    return path


def measure_row(index, entry, actual_model, voice, case, repeat, stamp,
                model_id, api_key, calls):
    text = case["written"]
    cached_path = cache_path_for(actual_model, voice, text, repeat)
    if not cached_path.exists():
        if calls["tts"] >= HARD_MAX_TTS_CALLS or calls["chars"] + len(text) > HARD_MAX_CHARS:
            return {
                "model_key": entry["key"], "voice": voice, "case_id": case["id"],
                "input": text, "chars": len(text), "repeat": repeat,
                "skipped": "hard limit reached",
            }
    stored = rest_call_for(entry, actual_model, voice,
                           f"voices_{entry['key']}_{voice}_{case['id']}",
                           text, repeat, model_id, api_key)
    if not stored.get("cached"):
        calls["tts"] += 1
        calls["chars"] += len(text)
    else:
        calls["cached"] += 1
    path = save_audio(stored, stamp, index, entry["key"], voice, case["id"], repeat)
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
        "model_key": entry["key"],
        "voice": voice,
        "case_id": case["id"],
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


def apply_detector(run):
    """Recompute flags from transcripts and copy one clip per input/model/voice."""
    LISTEN_DIR.mkdir(parents=True, exist_ok=True)
    case_map = {c["id"]: c for c in CASES}
    for model in run["models"]:
        for voice_block in model["voices"]:
            for case in voice_block["cases"]:
                control_text = case_map[case["id"]]["control"]
                for row in case["rows"]:
                    row["flags"] = []
                    row["flagged"] = False
                    row["parse"] = None
                    row["expected"] = parse_clean(control_text)
                    row["listen_copy"] = None
                    if row.get("skipped"):
                        continue
                    if row.get("transcript") is not None:
                        row["parse"] = parse_clean(row["transcript"])
                        row["flags"] = compare_texts(control_text, row["transcript"],
                                                     case["id"])
                        row["flagged"] = bool(row["flags"])
                    if row["repeat"] == 1 and row.get("audio_file"):
                        src = RAW_DIR / row["audio_file"]
                        dest = LISTEN_DIR / (
                            f"{model['key']}_{voice_block['voice']}_{case['id']}_r1.wav"
                        )
                        if src.is_file():
                            shutil.copyfile(src, dest)
                            row["listen_copy"] = f"data/raw/listen/voices/{dest.name}"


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
        "# Voice check: does a different Hindi voice change number reading? (suspect)",
        "",
        f"Run (UTC): {run['timestamp_utc']}. Models: {LATEST_PUBLIC}, bulbul:v4-flash and "
        f"bulbul:v3. Language: {LANGUAGE}.",
        f"Inputs: the same three Hindi sentences as the model comparison (10-15 mg, "
        f"100-200 mg, .5 mg). Voices per model: 3. Repeats per input, model and voice: "
        f"{REPEATS}.",
        "",
        f"Status: the {len(EAR_HEARD)} repeat-1 clips the user listened to (10-15 mg, "
        "three voices on each model) are confirmed by ear (see the listening note). "
        "All other clips are SUSPECT: no person has listened to them. A flag is a "
        "possible meaning change seen in the Saaras transcript, not a confirmed bug.",
        "",
        "## User listening note",
        "",
        "- The user listened to repeat 1 of the nine `10-15 mg` clips in "
        "`data/raw/listen/voices/` and heard:",
        "  - latest (`sarvam-latest-tts`), all 3 voices (`simran_hi_narration`, "
        "`anand_hi_documentary`, `sanchita_hi_romantic`): \"एक शून्य एक पाँच mg\".",
        "  - bulbul:v4-flash, all 3 voices (`simran_hi_narration`, `ritu_hi_customer`, "
        "`aparna_hi_customer`): \"एक शून्य एक पाँच mg\".",
        "  - bulbul:v3, all 3 voices (`priya`, `shubh`, `suhani`): "
        "\"दस से पंद्रह मिलीग्राम\".",
        "- These 9 clips are confirmed by ear. Every other clip (all repeat 2 clips, all "
        "`100-200 mg` and `.5 mg` clips, and any other repeat 1) is a suspect: no person "
        "has listened to it.",
        "",
        "## Voices",
        "",
        "| model | voice | source |",
        "|---|---|---|",
    ]
    for entry in MODELS:
        for voice, note in entry["voices"]:
            lines.append(f"| {entry['label']} | `{voice}` | {note} |")
    lines += [
        "",
        "## Method",
        "",
        "- Each input is one of the three written Hindi sentences from the model "
        "comparison. The spelled-out control sentence from that comparison is used only "
        "as reference text by the detector; no control audio is generated in this run.",
        f"- Each input runs {REPEATS} times on each model with each of 3 Hindi voices. "
        "Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode "
        "transcribe) call. All responses are cached by the full request and repeat "
        "number; cached clips from the earlier model comparison are reused for the "
        "matching model and voice.",
        "- The detector parses each transcript and the spelled-out control text with the "
        "shared number parser and flags: `lost_minus`, `lost_decimal`, `lost_digit`, "
        "`changed_amount` (same digits grouped differently, for example `10-15` -> `1015`).",
        "- Warnings from the TTS response are recorded for every clip.",
        "- One repeat-1 clip per input, model and voice (27 wav files) is copied to "
        "`data/raw/listen/voices/`.",
        "",
        "## Summary by model and voice",
        "",
        "| model | voice | input | clips flagged | flags seen | warnings (per clip) | "
        "confirmed by ear (repeat 1) |",
        "|---|---|---|---|---|---|---|",
    ]
    for model in run["models"]:
        for voice_block in model["voices"]:
            for case in voice_block["cases"]:
                rows = [r for r in case["rows"] if not r.get("skipped")]
                flagged = [r for r in rows if r.get("flagged")]
                flag_names = sorted({f for r in flagged for f in r["flags"]})
                key = (model["key"], voice_block["voice"], case["id"])
                if key in EAR_HEARD:
                    ear = (f"1 of {len(rows)} (repeat 1: heard "
                           f"{EAR_HEARD[key]})")
                else:
                    ear = f"0 of {len(rows)}"
                lines.append(
                    f"| {model['label']} | `{voice_block['voice']}` | {case['id']} | "
                    f"{len(flagged)} of {len(rows)} | {', '.join(flag_names) or '(none)'} | "
                    f"{warning_counts(rows)} | {ear} |"
                )
    lines.append("")

    for model in run["models"]:
        for voice_block in model["voices"]:
            voice = voice_block["voice"]
            lines += [
                f"## {model['label']} ({voice})",
                "",
            ]
            for case in voice_block["cases"]:
                expected = parse_clean(next(c["control"] for c in CASES
                                            if c["id"] == case["id"]))
                rows = [r for r in case["rows"] if not r.get("skipped")]
                flagged = [r for r in rows if r.get("flagged")]
                lines += [
                    f"### {case['id']} ({case['note']})",
                    "",
                    f"Input: `{case['input']}` ({len(case['input'])} chars). "
                    f"Expected digits from the spelled-out control: "
                    f"`{expected['digits'] or '(none)'}`. Flagged: {len(flagged)} of "
                    f"{len(rows)}.",
                    "",
                    "| repeat | input | transcript | digits got | flags | ear check | "
                    "warnings | TTS request_id | STT request_id | audio | copied to |",
                    "|---|---|---|---|---|---|---|---|---|---|---|",
                ]
                for row in case["rows"]:
                    if row.get("skipped"):
                        lines.append(
                            f"| {row['repeat']} | `{cell(row['input'])}` | skipped: "
                            f"{row['skipped']} | - | - | - | - | - | - | - | - |"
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
                            f"no transcript (HTTP {row.get('status_code')}: "
                            f"{cell(row.get('error'))}) | - | - | not listened (suspect) | "
                            f"{warns} | {row.get('request_id') or '-'} | {cell(stt_id)} | "
                            "- | - |"
                        )
                        continue
                    p = row.get("parse") or {"digits": ""}
                    stt = row.get("stt") or {}
                    stt_id = stt.get("request_id") or ("error" if "error" in stt else "-")
                    audio = f"`data/raw/{row['audio_file']}`" if row.get("audio_file") else "-"
                    copied = f"`{row['listen_copy']}`" if row.get("listen_copy") else "-"
                    flags = ", ".join(row["flags"]) or "(none)"
                    ear = ear_cell(model["key"], voice, case["id"], row["repeat"])
                    lines.append(
                        f"| {row['repeat']} | `{cell(row['input'])}` | "
                        f"`{cell(row['transcript'])}` | `{cell(p['digits'] or '(none)')}` | "
                        f"{flags} | {ear} | {warns} | {row.get('request_id') or '-'} | "
                        f"{stt_id} | {audio} | {copied} |"
                    )
                lines.append("")

    lines += [
        "## Calls and credits",
        "",
        f"- New TTS calls this run: {calls.get('tts', 0)}. New TTS input chars: "
        f"{calls.get('chars', 0)}. Cached TTS calls reused: {calls.get('cached', 0)}.",
        f"- Saaras calls: one per transcribed clip, up to "
        f"{len(CASES) * REPEATS * 3 * len(MODELS)}.",
        "- Estimated credits: TTS ₹2.00 per 1,000 chars for bulbul:v4-flash and "
        "₹3.00 per 1,000 chars for bulbul:v3 (public pay-as-you-go prices). The latest "
        "model was estimated at the v4 Flash rate because its public rate is not listed. "
        "Saaras was estimated at ₹0.49 per minute and 5 s per clip. Actual billing was "
        "not checked.",
        "",
        "## Open questions",
        "",
        f"- The {len(EAR_HEARD)} repeat-1 10-15 mg clips are confirmed by ear (three voices "
        "on each model). Every other voice-check clip is a suspect: no person listened "
        "to it.",
        "- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; "
        "a flag is a possible meaning change in the transcript, not proof that the audio "
        "changed meaning.",
        "- The v3 voices (`priya`, `shubh`, `suhani`) are short names; the latest model "
        "and v4 Flash use persona IDs. Some voice names differ between models, so the "
        "same name does not guarantee the same sound across models.",
        "- Status codes, warnings and transcripts are real responses; audio is in "
        "`data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Check Hindi voice effect on number reading.")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--stamp", default=None,
                        help="Rewrite findings from a saved run JSON (no API calls).")
    args = parser.parse_args()

    env_model_id = os.environ.get("TTS_MODEL_ID")
    if args.stamp:
        raw_path = RAW_DIR / f"voices_run_{args.stamp}.json"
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
        print(f"\n== Model: {entry['label']} ==")
        model_entry = {
            "key": entry["key"],
            "label": entry["label"],
            "model": entry["public_model"],
            "voices": [],
        }
        for voice, note in entry["voices"]:
            print(f"\n-- Voice: {voice} ({note}) --")
            voice_block = {"voice": voice, "note": note, "cases": []}
            first_call = True
            for case in CASES:
                rows = []
                print(f"  case {case['id']}: {case['written']}")
                for repeat in range(1, REPEATS + 1):
                    index += 1
                    row = measure_row(index, entry, actual_model, voice, case, repeat,
                                      stamp, model_id, api_key, calls)
                    rows.append(row)
                    if row.get("skipped"):
                        print(f"    r{repeat}: skipped ({row['skipped']})")
                    else:
                        print(
                            f"    r{repeat}: status={row['status_code']} "
                            f"warnings={row['warnings']} cached_tts={row['tts_cached']} "
                            f"transcript={row['transcript']}"
                        )
                    if row.get("status_code") in (400, 422) and first_call:
                        print(f"\n{entry['label']} voice {voice} was rejected.")
                        print(f"Status: {row.get('status_code')}")
                        print(f"Error: {row.get('error')}")
                        print("Stopped before sending more calls. No findings written.")
                        return 1
                    first_call = False
                voice_block["cases"].append({
                    "id": case["id"],
                    "note": case["note"],
                    "input": case["written"],
                    "rows": rows,
                })
            model_entry["voices"].append(voice_block)
        run["models"].append(model_entry)

    write_findings(run, model_id)
    flagged = [
        (model["key"], vb["voice"], case["id"], row["repeat"], row["flags"])
        for model in run["models"] for vb in model["voices"]
        for case in vb["cases"] for row in case["rows"]
        if row.get("flagged")
    ]
    print(f"\nNew TTS calls: {calls['tts']}, TTS input chars: {calls['chars']}, "
          f"cached: {calls['cached']}")
    print(f"Flagged clips: {len(flagged)}")
    for model_key, voice, case_id, repeat, flags in flagged:
        print(f"  {model_key} {voice} {case_id} r{repeat}: {', '.join(flags)}")
    raw_path = RAW_DIR / f"voices_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id),
                        encoding="utf-8")
    print(f"Run data: {raw_path}")
    print(f"Findings saved to: {FINDINGS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
