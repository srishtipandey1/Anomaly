"""Hunt meaning changes in spoken numbers and signs (suspect report).

For nine short Hindi sentences with a sign or number written as symbols
(negative temperature, decimal dose, range, time, Indian-grouped rupee
amount, phone number, fraction, percent drop, "2x"), send four forms:
  1. the symbols as written
  2. the same text with <angry> before it
  3. the same text with <whisper> before it
  4. a control with every symbol spelled out in Hindi words
Three repeats per form (108 TTS calls). Transcribe every clip with Saaras.

Because Saaras may rewrite numbers itself (digits, words, Devanagari
digits), compare each transcript with the spelled-out control transcript
of the same repeat. Parse minus, decimal marker and digit signature from
both. Flag only possible meaning changes:
  lost_minus    - the control has a minus and the transcript has none
  lost_decimal  - the control has a decimal and the transcript has none
  lost_digit    - the digit signature is shorter than the control's
  changed_amount- the digit signature differs in another way

Every flagged clip is copied to data/raw/listen/meaning/. All results are
suspects until a person listens to them. Nothing here calls a bug.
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

from src.stt import transcribe  # noqa: E402
from src.typo_hunt import (  # noqa: E402
    CACHE_DIR,
    LANGUAGE,
    RAW_DIR,
    SPEAKER,
    cache_key,
    clean,
    env_values,
    payload_for,
    rest_call,
)

REPEATS = 3
HARD_MAX_TTS_CALLS = 120
HARD_MAX_CHARS = 5000
LISTEN_DIR = RAW_DIR / "listen" / "meaning"
FINDINGS = ROOT / "findings" / "meaning.md"

FORMS = [
    ("written", "", "symbols as written"),
    ("angry", "<angry>", "same text with <angry>"),
    ("whisper", "<whisper>", "same text with <whisper>"),
    ("control", "", "everything spelled out in Hindi words"),
]

# Each case: id, note, written symbols, spelled-out Hindi control.
CASES = [
    {
        "id": "negative_temperature",
        "note": "negative temperature (-5°C)",
        "written": "तापमान -5°C है।",
        "control": "तापमान माइनस पांच डिग्री सेल्सियस है।",
    },
    {
        "id": "decimal_dose",
        "note": "decimal medicine dose (0.5 ml)",
        "written": "दवा की खुराक 0.5 ml है।",
        "control": "दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।",
    },
    {
        "id": "range_5_10",
        "note": "range (5-10)",
        "written": "खुराक 5-10 गोलियां हैं।",
        "control": "खुराक पांच से दस गोलियां हैं।",
    },
    {
        "id": "time_12_05",
        "note": "time (12:05)",
        "written": "समय 12:05 है।",
        "control": "समय बारह बजकर पांच मिनट है।",
    },
    {
        "id": "rupee_grouping",
        "note": "Indian grouping (₹1,05,000)",
        "written": "कीमत ₹1,05,000 है।",
        "control": "कीमत एक लाख पांच हजार रुपये है।",
    },
    {
        "id": "phone_number",
        "note": "phone number (10 digits)",
        "written": "मेरा नंबर 9876543210 है।",
        "control": "मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।",
    },
    {
        "id": "fraction_half",
        "note": "fraction (1/2)",
        "written": "मैंने 1/2 कप दूध पिया।",
        "control": "मैंने आधा कप दूध पिया।",
    },
    {
        "id": "percent_drop",
        "note": "percentage drop (-20%)",
        "written": "दाम -20% गिरा है।",
        "control": "दाम माइनस बीस प्रतिशत गिरा है।",
    },
    {
        "id": "times_2x",
        "note": "\"2x\" multiplier",
        "written": "रफ्तार 2x है।",
        "control": "रफ्तार दो गुना है।",
    },
]

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

NUM_WORDS = {
    "शून्य": 0, "सुन्ना": 0, "जीरो": 0, "zero": 0,
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5, "छह": 6,
    "छः": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10, "ग्यारह": 11, "बारह": 12,
    "तेरह": 13, "चौदह": 14, "पंद्रह": 15, "सोलह": 16, "सत्रह": 17, "अठारह": 18,
    "उन्नीस": 19, "बीस": 20, "तीस": 30, "चालीस": 40, "पचास": 50, "साठ": 60,
    "सत्तर": 70, "अस्सी": 80, "नब्बे": 90,
}
SCALES = {"सौ": 100, "हजार": 1000, "हज़ार": 1000, "लाख": 100000}
HALF_WORDS = {"आधा": 0.5, "आधी": 0.5, "अर्ध": 0.5}
MINUS_WORDS = {"माइनस", "मायनस", "minus", "नेगेटिव", "negative", "ऋण"}
DECIMAL_WORDS = {"दशमलव", "दसमलव", "point", "पॉइंट", "पोइंट", "प्वाइंट"}

# User listening check: all 9 flagged range clips heard "पाँच एक शून्य" (five one zero).
RANGE_HEARD = 'heard "पाँच एक शून्य" (five one zero)'
CONFIRMED_BY_EAR = {
    ("range_5_10", form, repeat): (
        f"data/raw/listen/meaning/range_5_10_{form}_r{repeat}.wav",
        RANGE_HEARD,
    )
    for form in ("written", "angry", "whisper")
    for repeat in (1, 2, 3)
}

ATOM_RE = re.compile(r"\d+\s*/\s*\d+|\d[\d,]*(?:\.\d+)?|[A-Za-z\u0900-\u097F]+")
WORD_RE = re.compile(r"[A-Za-z\u0900-\u097F]+")


def canon_int(value):
    return str(int(value))


def canon_decimal(value):
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    return text.replace(".", "")


FRACTION_SEP = r"(?:बटा|बाई|भाई|by|upon)"


def _num_or_word(token):
    if token.isdigit():
        return int(token)
    return NUM_WORDS.get(token)


def expand_word_fractions(text):
    def repl(match):
        a = _num_or_word(match.group(1))
        b = _num_or_word(match.group(2))
        if a is None or b is None or b == 0:
            return match.group(0)
        return f" {a}/{b} "
    return re.sub(
        rf"(\d+|[A-Za-z\u0900-\u097F]+)\s+{FRACTION_SEP}\s+(\d+|[A-Za-z\u0900-\u097F]+)",
        repl,
        text,
    )


def parse_meaning(text):
    """Extract minus presence, decimal presence, and a digit signature."""
    t = (text or "").translate(DEV_DIGITS).lower()
    t = expand_word_fractions(t)
    words = WORD_RE.findall(t)
    minus = bool(re.search(r"(?<![\d])[-−–]\s*\d", t)) or any(w in MINUS_WORDS for w in words)
    decimal = bool(re.search(r"\d\s*\.\s*\d", t)) or any(w in DECIMAL_WORDS for w in words)

    atoms = []
    for match in ATOM_RE.finditer(t):
        s = match.group(0)
        if "/" in s:
            a, b = [int(part.strip()) for part in s.split("/")]
            atoms.append(("frac", a / b if b else 0.0))
        elif s[0].isdigit():
            raw = s.replace(",", "")
            if "." in raw:
                atoms.append(("dec", float(raw)))
            else:
                atoms.append(("int", int(raw)))
        else:
            atoms.append(("word", s))

    sigs = []
    i = 0
    while i < len(atoms):
        kind, val = atoms[i]
        if kind == "frac":
            sigs.append(canon_decimal(val))
            i += 1
        elif kind == "dec":
            sigs.append(canon_decimal(val))
            i += 1
        elif kind == "int":
            sigs.append(canon_int(val))
            i += 1
        else:
            w = val
            if w in MINUS_WORDS or w in DECIMAL_WORDS:
                i += 1
            elif w in HALF_WORDS:
                sigs.append(canon_decimal(HALF_WORDS[w]))
                i += 1
            elif w in NUM_WORDS or w in SCALES:
                run = []
                j = i
                while j < len(atoms) and atoms[j][0] == "word" and (
                    atoms[j][1] in NUM_WORDS or atoms[j][1] in SCALES
                ):
                    run.append(atoms[j][1])
                    j += 1
                if any(x in SCALES for x in run):
                    total = 0
                    current = 0
                    for x in run:
                        if x in SCALES:
                            if current == 0:
                                current = 1
                            current *= SCALES[x]
                            total += current
                            current = 0
                        else:
                            current += NUM_WORDS[x]
                    total += current
                    sigs.append(canon_int(total))
                else:
                    for x in run:
                        sigs.append(canon_int(NUM_WORDS[x]))
                i = j
            else:
                i += 1
    return {
        "minus": minus,
        "decimal": decimal,
        "digits": "".join(sigs),
        "tokens": sigs,
    }


def same_spelling_format(control_parse, variant_parse):
    """True when different number tokens are only a format difference."""
    c_tokens = control_parse["tokens"]
    v_tokens = variant_parse["tokens"]
    if control_parse["digits"] != variant_parse["digits"]:
        return False
    # Phone number spoken digit by digit (10 single digits) vs one number.
    if len(c_tokens) >= 4 and all(len(t) == 1 for t in c_tokens):
        return True
    # Decimal words split ("शून्य दशमलव पांच") vs one decimal number ("0.5").
    if control_parse["decimal"] and variant_parse["decimal"]:
        return True
    return c_tokens == v_tokens


def compare(control_parse, variant_parse):
    """Return flag names for possible meaning changes against the control."""
    flags = []
    if control_parse["minus"] and not variant_parse["minus"]:
        flags.append("lost_minus")
    if control_parse["decimal"] and not variant_parse["decimal"]:
        flags.append("lost_decimal")
    if variant_parse["digits"] != control_parse["digits"]:
        if len(variant_parse["digits"]) < len(control_parse["digits"]):
            flags.append("lost_digit")
        else:
            flags.append("changed_amount")
    elif not same_spelling_format(control_parse, variant_parse):
        flags.append("changed_amount")
    return flags


def row_text(case, form):
    tag = dict((f[0], f[1]) for f in FORMS)[form]
    base = case["control"] if form == "control" else case["written"]
    return tag + base


def plan_text():
    env_values()
    total_calls = len(CASES) * len(FORMS) * REPEATS
    total_chars = 0
    cached = 0
    lines = [
        f"Speaker: {SPEAKER} ({LANGUAGE})",
        f"Repeats per form: {REPEATS}",
        f"Cases: {len(CASES)}, forms per case: {len(FORMS)} "
        "(as written, <angry>, <whisper>, spelled-out control)",
        "",
    ]
    for case in CASES:
        lines.append(f"  {case['id']}: {case['note']}")
        lines.append(f"    written : {case['written']}  ({len(case['written'])} chars)")
        lines.append(f"    control : {case['control']}  ({len(case['control'])} chars)")
        for form, tag, _label in FORMS:
            text = row_text(case, form)
            total_chars += len(text) * REPEATS
            for repeat in range(1, REPEATS + 1):
                key = cache_key(payload_for(text), repeat)
                if (CACHE_DIR / f"probe_{key}.json").exists():
                    cached += 1
    new_calls = total_calls - cached
    lines += [
        "",
        f"Plan: {total_calls} TTS calls + up to {total_calls} Saaras calls, {total_chars} TTS input chars.",
        f"Cache: {cached} TTS call(s) already cached, so up to {new_calls} new TTS calls "
        f"+ {new_calls} new Saaras calls, {total_chars} input chars at most.",
        f"Hard limit: {HARD_MAX_TTS_CALLS} TTS calls and {HARD_MAX_CHARS} TTS input chars; "
        "this plan is under both.",
        "Detector compares each transcript with the spelled-out control and flags only "
        "lost minus, lost decimal, lost digit, or changed amount. Every clip stays a suspect. "
        "Flagged clips are copied to data/raw/listen/meaning/.",
    ]
    if total_calls > HARD_MAX_TTS_CALLS or total_chars > HARD_MAX_CHARS:
        raise RuntimeError("Plan is over the hard limit.")
    return "\n".join(lines)


def save_audio(stored, stamp, index, case_id, form, repeat):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    path = RAW_DIR / f"meaning_{stamp}_{index:02d}_{case_id}_{form}_{rid}_r{repeat}.wav"
    path.write_bytes(data)
    return path


def measure_row(index, case, form, repeat, stamp, model_id, api_key, calls):
    text = row_text(case, form)
    payload = payload_for(text)
    cached_path = CACHE_DIR / f"probe_{cache_key(payload, repeat)}.json"
    if not cached_path.exists():
        if calls["tts"] >= HARD_MAX_TTS_CALLS or calls["chars"] + len(text) > HARD_MAX_CHARS:
            return {
                "case_id": case["id"], "form": form, "input": text, "repeat": repeat,
                "skipped": "hard limit reached",
            }
    stored = rest_call(f"meaning_{case['id']}_{form}", text, repeat, model_id, api_key)
    if not stored.get("cached"):
        calls["tts"] += 1
        calls["chars"] += len(text)
    else:
        calls["cached"] += 1
    path = save_audio(stored, stamp, index, case["id"], form, repeat)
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
        "case_id": case["id"],
        "form": form,
        "input": text,
        "chars": len(text),
        "repeat": repeat,
        "status_code": stored.get("status_code"),
        "request_id": stored.get("request_id"),
        "warnings": stored.get("warnings"),
        "error": stored.get("error_text") or stored.get("response_text"),
        "tts_cached": stored.get("cached"),
        "audio_file": path.name if path else None,
        "stt": stt,
        "transcript": transcript,
    }


def apply_detector(run):
    """Recompute flags from transcripts and copy flagged clips."""
    LISTEN_DIR.mkdir(parents=True, exist_ok=True)
    for case in run["cases"]:
        controls = {r["repeat"]: r for r in case["rows"] if r["form"] == "control"
                    and r.get("transcript") is not None}
        first_control = next((r for r in case["rows"] if r["form"] == "control"
                              and r.get("transcript") is not None), None)
        for row in case["rows"]:
            if row.get("skipped"):
                row["flags"] = []
                row["flagged"] = False
                row["parse"] = None
                row["control_request_id"] = None
                continue
            row["parse"] = parse_meaning(row["transcript"]) if row.get("transcript") is not None else None
            row["flags"] = []
            row["control_request_id"] = None
            if row["form"] == "control":
                row["flagged"] = False
                continue
            ref = controls.get(row["repeat"]) or first_control
            if row.get("transcript") is None or ref is None:
                row["flagged"] = False
                continue
            row["control_request_id"] = ref.get("request_id")
            row["flags"] = compare(parse_meaning(ref["transcript"]),
                                   parse_meaning(row["transcript"]))
            row["flagged"] = bool(row["flags"])
            if row["flagged"] and row.get("audio_file"):
                src = RAW_DIR / row["audio_file"]
                dest = LISTEN_DIR / f"{row['case_id']}_{row['form']}_r{row['repeat']}.wav"
                if src.is_file():
                    shutil.copyfile(src, dest)
                    row["listen_copy"] = f"data/raw/listen/meaning/{dest.name}"
                else:
                    row["listen_copy"] = None
            elif not row["flagged"]:
                row["listen_copy"] = None


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def write_findings(run, model_id):
    apply_detector(run)
    calls = run.get("calls") or {}
    lines = [
        "# Meaning hunt: spoken signs and numbers (suspect)",
        "",
        f"Run (UTC): {run['timestamp_utc']}. Model: sarvam-latest-tts. Speaker: {SPEAKER}. "
        f"Language: {LANGUAGE}.",
        f"Cases: {len(CASES)}. Forms per case: 4 (as written, `<angry>`, `<whisper>`, "
        f"spelled-out control). Repeats per form: {REPEATS}.",
        "",
        "Status: the 9 flagged range clips (`range_5_10`, forms written/angry/whisper, "
        "repeats 1-3) are confirmed by ear: the user heard \"पाँच एक शून्य\" (five one zero) "
        "in all of them. All other 99 clips are SUSPECT: no person has listened to them. "
        "The fraction whisper repeat-3 clip was not listened to and stays suspect. A flag is "
        "a possible meaning change seen in the Saaras transcript, not a confirmed bug.",
        "",
        "## User listening note",
        "",
        "- The user listened to all 9 flagged range clips in `data/raw/listen/meaning/` "
        "(case `range_5_10`, forms written/angry/whisper, repeats 1-3) and heard "
        "\"पाँच एक शून्य\" (five one zero) in all of them. They are confirmed by ear for "
        "those 9 clips only.",
        "- The fraction whisper repeat-3 clip (`fraction_half_whisper_r3.wav`) was not listened "
        "to and stays suspect.",
        "",
        "## Method",
        "",
        "- Each case has one short Hindi sentence with a sign or number written as symbols "
        "(as written), the same sentence with `<angry>` before it, the same with `<whisper>` "
        "before it, and a control where every symbol is spelled out in Hindi words (including "
        "`माइनस` for a minus).",
        "- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call. "
        f"{REPEATS} repeats per form, all cached by the full request and repeat number.",
        "- Saaras may rewrite numbers itself (digits, number words, Devanagari digits), so each "
        "transcript is compared with the spelled-out control transcript of the same repeat. "
        "The parser reads minus markers (`माइनस`, `minus`, `नेगेटिव`, a `-` before a digit), "
        "decimal markers (`दशमलव`, `point`, a digit dot digit), number words 0-20 and tens, "
        "`सौ`/`हजार`/`लाख` scales, `आधा` for 0.5, fraction words (`बटा`, `बाई`, `भाई`, `by`), "
        "and a digit signature (all digits in order, commas and dots removed, fractions as decimals).",
        "- Flags: `lost_minus` (control has a minus, transcript has none), `lost_decimal` "
        "(control has a decimal marker, transcript has none), `lost_digit` (digit signature is "
        "shorter than the control's), `changed_amount` (digit signature differs in another way, "
        "or the same digits are grouped differently, for example the range `5-10` written as "
        "`510`). A phone number spoken as single digits and a decimal written as words are "
        "accepted as format differences. Control rows are references and are never flagged.",
        "- Every flagged clip is copied to `data/raw/listen/meaning/`.",
        "",
        "## Summary",
        "",
        "| case | written input | control input | form | flagged clips | flags seen | confirmed by ear |",
        "|---|---|---|---|---|---|---|",
    ]
    for case in run["cases"]:
        for form, tag, label in FORMS:
            rows = [r for r in case["rows"] if r["form"] == form]
            done = [r for r in rows if not r.get("skipped")]
            flagged = [r for r in done if r.get("flagged")]
            flag_names = sorted({f for r in flagged for f in r["flags"]})
            ear_count = sum(
                1 for r in done
                if (case["id"], form, r["repeat"]) in CONFIRMED_BY_EAR
            )
            lines.append(
                f"| {case['id']} | `{cell(case['written'])}` | `{cell(case['control'])}` | "
                f"{form} ({label}) | {len(flagged)} of {len(done)} | "
                f"{', '.join(flag_names) or '(none)'} | "
                f"{ear_count} of {len(done)}" + (
                    f" ({RANGE_HEARD})" if ear_count else ""
                ) + " |"
            )
    lines.append("")

    for case in run["cases"]:
        lines += [
            f"### {case['id']} ({case['note']})",
            "",
            f"Written: `{case['written']}` ({len(case['written'])} chars).",
            f"Spelled-out control: `{case['control']}` ({len(case['control'])} chars).",
            "",
            "| form | repeat | input | transcript | minus | decimal | digits | flags | "
            "ear check | TTS request_id | STT request_id | audio | copied to |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for row in case["rows"]:
            if row.get("skipped"):
                lines.append(
                    f"| {row['form']} | {row['repeat']} | `{cell(row['input'])}` | "
                    f"skipped: {row['skipped']} | - | - | - | - | - | - | - | - | - |"
                )
                continue
            if row.get("status_code") != 200 or row.get("transcript") is None:
                stt = row.get("stt") or {}
                stt_id = stt.get("request_id") or (f"error: {stt.get('error')}" if "error" in stt else "-")
                lines.append(
                    f"| {row['form']} | {row['repeat']} | `{cell(row['input'])}` | "
                    f"no transcript (HTTP {row.get('status_code')}: {cell(row.get('error'))}) | "
                    f"- | - | - | - | not listened | {row.get('request_id') or '-'} | {stt_id} | - | - |"
                )
                continue
            p = row["parse"] or {"minus": False, "decimal": False, "digits": ""}
            stt = row.get("stt") or {}
            stt_id = stt.get("request_id") or ("error" if "error" in stt else "-")
            audio = f"`data/raw/{row['audio_file']}`" if row.get("audio_file") else "-"
            copied = f"`{row['listen_copy']}`" if row.get("listen_copy") else "-"
            ear = CONFIRMED_BY_EAR.get((case["id"], row["form"], row["repeat"]))
            ear_cell = f"confirmed by ear: {ear[1]}" if ear else "not listened"
            lines.append(
                "| {form} | {rep} | `{inp}` | `{tr}` | {minus} | {dec} | `{dig}` | {flags} | "
                "{ear} | {rid} | {sid} | {audio} | {copied} |".format(
                    form=row["form"],
                    rep=row["repeat"],
                    inp=cell(row["input"]),
                    tr=cell(row["transcript"]),
                    minus="yes" if p["minus"] else "no",
                    dec="yes" if p["decimal"] else "no",
                    dig=cell(p["digits"] or "(none)"),
                    flags=", ".join(row["flags"]) or "(none)",
                    ear=ear_cell,
                    rid=row.get("request_id") or "-",
                    sid=stt_id,
                    audio=audio,
                    copied=copied,
                )
            )
        lines.append("")

    lines += [
        "## Calls",
        "",
        f"- New TTS calls this run: {calls.get('tts', 0)}. TTS input chars: {calls.get('chars', 0)}. "
        f"Cached TTS calls reused: {calls.get('cached', 0)}.",
        f"- Saaras calls: one per transcribed clip, up to {len(CASES) * len(FORMS) * REPEATS}.",
        "",
        "## Open questions",
        "",
        "- The 9 flagged range clips are confirmed by ear. The other 99 clips are suspects; "
        "the fraction whisper repeat-3 clip was not listened to.",
        "- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; "
        "a flag is a possible meaning change in the transcript, not proof that the audio changed meaning.",
        "- The parser knows number words 0-20, tens, hundred/thousand/lakh, `आधा`, and common "
        "minus/decimal words. Other spoken forms (for example `साढ़े` or a missed `%`) may not be parsed.",
        "- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Hunt meaning changes in spoken signs and numbers.")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--stamp", default=None, help="Rewrite findings from a saved run JSON (no API calls).")
    args = parser.parse_args()

    model_id = os.environ.get("TTS_MODEL_ID")
    if args.stamp:
        raw_path = RAW_DIR / f"meaning_run_{args.stamp}.json"
        run = json.loads(raw_path.read_text(encoding="utf-8"))
        write_findings(run, model_id)
        raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id),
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
        "cases": [],
        "calls": calls,
    }

    index = 0
    for case in CASES:
        rows = []
        print(f"\n== {case['id']} ({case['note']}) ==")
        for form, tag, label in FORMS:
            for repeat in range(1, REPEATS + 1):
                index += 1
                row = measure_row(index, case, form, repeat, stamp, model_id, api_key, calls)
                rows.append(row)
                if row.get("skipped"):
                    print(f"  {form} r{repeat}: skipped ({row['skipped']})")
                else:
                    print(
                        f"  {form} r{repeat}: status={row['status_code']} "
                        f"warnings={row['warnings']} transcript={row['transcript']}"
                    )
        run["cases"].append({
            "id": case["id"],
            "note": case["note"],
            "written": case["written"],
            "control": case["control"],
            "rows": rows,
        })

    write_findings(run, model_id)
    flagged = [
        (case["id"], row["form"], row["repeat"], row["flags"], row.get("listen_copy"))
        for case in run["cases"] for row in case["rows"]
        if row.get("flagged")
    ]
    print(f"\nNew TTS calls: {calls['tts']}, TTS input chars: {calls['chars']}, cached: {calls['cached']}")
    print(f"Flagged clips: {len(flagged)}")
    for case_id, form, repeat, flags, copy in flagged:
        print(f"  {case_id} {form} r{repeat}: {', '.join(flags)} -> {copy}")
    raw_path = RAW_DIR / f"meaning_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id), encoding="utf-8")
    print(f"Run data: {raw_path}")
    print(f"Findings saved to: {FINDINGS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
