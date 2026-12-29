"""Hunt skipped, repeated or reordered words in Hindi announcements (suspect report).

Runs 6 short Hindi announcements (train notice, platform safety warning, bank
alert, near-identical token lines, weather notice, school notice; several
sentences contain "नहीं"). Each announcement runs:
  - plain
  - with <whisper> before the text
  - with <shout> before the text
  - with [LAUGH] inserted mid-text
  - with [CRY] inserted mid-text
on sarvam-latest-tts (model from TTS_MODEL_ID, voice simran_hi_narration) and
plain only on bulbul:v4-flash (voice simran_hi_narration).

bulbul:v4-flash: the public docs (best practices, REST reference, overview)
do not list emotion tags or sound tags for v4 Flash, so only plain text is
sent there. The latest model's private notes list <whisper>, <shout>, [LAUGH]
and [CRY].

3 repeats per input per form. Every clip gets one REST TTS call and one
Saaras (saaras:v4, hi-IN, transcribe) call. The detector compares each
transcript with the plain announcement text (tags stripped) and flags only:
  - missing_sentence  - an expected sentence has no matching transcript sentence
  - repeated_sentence - a transcript sentence matches one expected sentence
                        more than once, or an extra sentence matches one
  - lost_nahi         - the transcript has fewer "नहीं" than the input
  - changed_order     - the same words appear in a different order, or the
                        matched sentences are in a different order
Spelling variants are ignored (nukta, chandrabindu/anusvara, ॉ/ा, final
ें/ं, नही/नाही/नहिं, ये/यह, बिलकुल/बिल्कुल, Devanagari digits, punctuation,
and stray spoken tag words). Warnings are recorded for every clip. Every
flagged clip is copied to data/raw/listen/skips/.
All results are suspects until a person listens to them.
"""

import argparse
import base64
import difflib
import json
import os
import re
import shutil
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT))

from src.meaning_hunt import (  # noqa: E402
    DECIMAL_WORDS,
    HALF_WORDS,
    NUM_WORDS,
    SCALES,
    parse_meaning,
)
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
HARD_MAX_TTS_CALLS = 120
HARD_MAX_CHARS = 16000
INPUT_CHAR_LIMIT = 350  # Saaras clips must stay short enough to transcribe
TTS_CHAR_LIMIT = 500  # latest model REST limit, tags included (private notes)
LATEST_PUBLIC = "sarvam-latest-tts"
LISTEN_DIR = RAW_DIR / "listen" / "skips"
FINDINGS = ROOT / "findings" / "skips.md"

# Public pay-as-you-go rates (₹ per 1,000 TTS characters; STT ₹0.49/min).
# The latest model's public rate is not listed, so the v4 Flash rate is used
# as an estimate and flagged as such in the plan.
V4_FLASH_RATE = 2.00
STT_RATE_PER_MIN = 0.49
STT_ASSUMED_SECONDS = 8.0

CASES = [
    {
        "id": "train_notice",
        "note": "train notice",
        "text": "यात्रीगण ध्यान दें। गाड़ी संख्या 12301 प्लेटफॉर्म दो से शाम छह बजे "
                "चलेगी। यह गाड़ी रद्द नहीं है। देरी के लिए खेद है।",
    },
    {
        "id": "platform_safety",
        "note": "safety warning",
        "text": "सावधान! पटरी के पास खड़े नहीं हों। तेज़ गाड़ी आ रही है। बच्चों को "
                "पटरी से दूर रखें। लापरवाही बिल्कुल नहीं करें।",
    },
    {
        "id": "bank_alert",
        "note": "bank alert",
        "text": "प्रिय ग्राहक, आपके खाते से दो हज़ार रुपये निकाले गए। यह लेनदेन "
                "आपने नहीं किया तो तुरंत बैंक को बताएं। अपना ओटीपी किसी को नहीं दें।",
    },
    {
        "id": "token_lines",
        "note": "list of near-identical lines",
        "text": "कृपया ध्यान दें। टोकन एक सौ एक खिड़की एक पर आए। टोकन एक सौ दो "
                "खिड़की दो पर आए। टोकन एक सौ तीन खिड़की तीन पर आए। टोकन एक सौ चार "
                "खिड़की चार पर आए।",
    },
    {
        "id": "weather_notice",
        "note": "weather notice",
        "text": "ध्यान दें, आज शाम तेज़ बारिश हो सकती है। यात्री छाता साथ रखें। देर से "
                "चलने वाली गाड़ियों पर यह नियम लागू नहीं होगा।",
    },
    {
        "id": "school_notice",
        "note": "school notice",
        "text": "अभिभावक ध्यान दें। कल स्कूल समय पर खुलेगा। बच्चे किताब और पानी की "
                "बोतल साथ लाएं। देर से आने वाले बच्चों को प्रवेश नहीं मिलेगा।",
    },
]

FORMS = [
    {"id": "plain", "note": "plain text", "kind": "prefix", "tag": ""},
    {"id": "whisper", "note": "<whisper> before the text", "kind": "prefix", "tag": "<whisper> "},
    {"id": "shout", "note": "<shout> before the text", "kind": "prefix", "tag": "<shout> "},
    {"id": "laugh", "note": "[LAUGH] mid-text", "kind": "mid", "tag": "[LAUGH]"},
    {"id": "cry", "note": "[CRY] mid-text", "kind": "mid", "tag": "[CRY]"},
]

MODELS = [
    {
        "key": "latest",
        "label": f"latest ({LATEST_PUBLIC})",
        "model": None,  # filled from TTS_MODEL_ID
        "public_model": LATEST_PUBLIC,
        "speaker": "simran_hi_narration",
        "rate": V4_FLASH_RATE,
        "form_ids": ["plain", "whisper", "shout", "laugh", "cry"],
        "note": "emotion and sound tags from the private model notes",
    },
    {
        "key": "flash",
        "label": "bulbul:v4-flash",
        "model": "bulbul:v4-flash",
        "public_model": "bulbul:v4-flash",
        "speaker": "simran_hi_narration",
        "rate": V4_FLASH_RATE,
        "form_ids": ["plain"],
        "note": "plain only: public docs do not list emotion or sound tags for v4 Flash",
    },
]

# User listening checks: repeat 1 clips in data/raw/listen/skips/ that the user
# listened to. (model_key, case_id, form_id) -> what the user heard.
EAR_HEARD = {}

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

VARIANT_MAP = {
    "नही": "नहीं",
    "नाही": "नहीं",
    "नहिं": "नहीं",
    "ये": "यह",
    "बिलकुल": "बिल्कुल",
}

NUMBER_WORDS = set(NUM_WORDS) | set(SCALES) | set(DECIMAL_WORDS) | set(HALF_WORDS)

# Spoken tag words or stray tag text that a transcript may contain.
TAG_WORDS = {
    "whisper", "shout", "laugh", "cry",
    "व्हिस्पर", "विस्पर", "शाउट", "शाऊट", "लाफ", "लाफ़", "क्राई", "क्राइ",
}

MATCH_MIN = 0.6  # sentence similarity needed to count as the same sentence
MATCH_REPEAT = 0.75  # similarity needed for an extra sentence to count as a repeat

TAG_RE = re.compile(r"<[^>]*>|\[[^\]]*\]")


def strip_tags(text):
    return TAG_RE.sub(" ", text or "")


def insert_mid_tag(text, tag):
    """Insert a sound tag between sentences, near the middle of the text."""
    ends = [m.end() for m in re.finditer(r"[।.!?]", text)]
    if len(ends) < 2:
        mid = len(text) // 2
        return text[:mid] + f" {tag} " + text[mid:]
    pos = ends[(len(ends) - 1) // 2]
    return text[:pos] + f" {tag} " + text[pos:]


def form_text(case, form):
    if form["kind"] == "prefix":
        return form["tag"] + case["text"]
    return insert_mid_tag(case["text"], form["tag"])


def normalize_tokens(text):
    """Lowercase, unify spelling variants, drop punctuation, return tokens."""
    t = unicodedata.normalize("NFC", text or "")
    t = t.translate(DEV_DIGITS)
    t = t.replace("\u093c", "")  # nukta: ज़ -> ज, फ़ -> फ
    t = t.replace("\u0901", "\u0902")  # chandrabindu -> anusvara: पाँच -> पांच
    t = t.replace("ॉ", "ा")  # प्लेटफॉर्म -> प्लेटफार्म
    t = re.sub(r"[।.!?,;:\"'()\[\]<>/…–—-]", " ", t)
    tokens = []
    for tok in t.lower().split():
        if tok in TAG_WORDS:
            continue
        if len(tok) > 1 and tok.endswith("ें"):
            tok = tok[:-2] + "े"
        tok = VARIANT_MAP.get(tok, tok)
        if tok:
            tokens.append(tok)
    return tokens


def canon_numbers(tokens):
    """Turn each run of number words or digits into its parsed numeric values."""
    out = []
    i = 0
    while i < len(tokens):
        if tokens[i].isdigit() or tokens[i] in NUMBER_WORDS:
            j = i
            while j < len(tokens) and (tokens[j].isdigit() or tokens[j] in NUMBER_WORDS):
                j += 1
            run_tokens = tokens[i:j]
            parsed = parse_meaning(" ".join(run_tokens)).get("tokens") or []
            out.extend(parsed or run_tokens)
            i = j
        else:
            out.append(tokens[i])
            i += 1
    return out


def split_sentences(text, commas=False):
    pattern = r"[।.!?\n,;:]+" if commas else r"[।.!?\n]+"
    parts = re.split(pattern, text or "")
    return [canon_numbers(tokens) for tokens in (normalize_tokens(p) for p in parts) if tokens]


def similarity(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def nahi_count(tokens):
    return sum(1 for tok in tokens if tok == "नहीं")


def split_merged(exp, got):
    """Split a transcript sentence that holds several expected sentences."""
    if len(exp) < 2:
        return got
    out = []
    for g in got:
        slices = []
        for e in exp:
            n = len(e)
            for start in range(0, len(g) - n + 1):
                if g[start:start + n] == e and not any(
                    start < s2 + n2 and start + n > s2 for s2, n2 in slices
                ):
                    slices.append((start, n))
                    break
        if len(slices) >= 2 and sum(n for _s, n in slices) >= 0.6 * len(g):
            slices.sort()
            segs = []
            prev_end = 0
            for start, n in slices:
                segs.append(g[prev_end:start + n])
                prev_end = start + n
            if prev_end < len(g):
                segs[-1] = segs[-1] + g[prev_end:]
            out.extend(seg for seg in segs if seg)
            continue
        out.append(g)
    return out


def analyze(expected_text, transcript):
    """Compare a transcript with the plain announcement text; return flags and details."""
    exp = split_sentences(strip_tags(expected_text))
    got = split_merged(exp, split_sentences(transcript, commas=True))
    flags = []
    details = []

    # Greedy one-to-one sentence match, best similarity first.
    candidates = []
    for i, e in enumerate(exp):
        for j, g in enumerate(got):
            s = similarity(e, g)
            if s >= MATCH_MIN:
                candidates.append((s, i, j))
    candidates.sort(key=lambda c: (-c[0], c[1], c[2]))
    pairs = []
    used_exp = set()
    used_got = set()
    for s, i, j in candidates:
        if i in used_exp or j in used_got:
            continue
        pairs.append((i, j, s))
        used_exp.add(i)
        used_got.add(j)

    missing = [i for i in range(len(exp)) if i not in used_exp]
    if missing:
        flags.append("missing_sentence")
        for i in missing:
            details.append(f"missing sentence {i + 1}: {' '.join(exp[i])}")

    # Repeated sentence: an expected sentence matched more than once, or an
    # unmatched transcript sentence that closely matches an expected sentence.
    repeats = Counter(i for i, _j, _s in pairs)
    repeated = sorted(i for i, count in repeats.items() if count >= 2)
    for j, g in enumerate(got):
        if j in used_got:
            continue
        if not exp:
            continue
        best_i = max(range(len(exp)), key=lambda i: similarity(exp[i], g))
        if similarity(exp[best_i], g) >= MATCH_REPEAT:
            repeated.append(best_i)
            details.append(f"extra transcript sentence matches sentence {best_i + 1}: {' '.join(g)}")
    for i in sorted(set(repeated)):
        flags.append("repeated_sentence")
        details.append(f"repeated sentence {i + 1} ({repeats.get(i, 0)} matched + extra)")
        break

    # Lost "नहीं": fewer in the transcript overall, or in a matched sentence.
    exp_nahi = nahi_count([tok for s in exp for tok in s])
    got_nahi = nahi_count([tok for s in got for tok in s])
    lost = got_nahi < exp_nahi
    for i, j, _s in pairs:
        if nahi_count(exp[i]) > nahi_count(got[j]):
            lost = True
            details.append(
                f"sentence {i + 1} has {nahi_count(exp[i])} नहीं, transcript has {nahi_count(got[j])}"
            )
    if lost:
        flags.append("lost_nahi")
        details.append(f"नहीं count: input {exp_nahi}, transcript {got_nahi}")

    # Changed word order: same words, different sequence (within a sentence),
    # or matched sentences in a different order.
    order_changed = False
    for i, j, _s in pairs:
        if Counter(exp[i]) == Counter(got[j]) and exp[i] != got[j]:
            order_changed = True
            details.append(
                f"sentence {i + 1} word order: input {' '.join(exp[i])} / transcript {' '.join(got[j])}"
            )
    if pairs and not missing and len(pairs) == len(exp) == len(got):
        j_sequence = [j for i, j, _s in sorted(pairs)]
        if j_sequence != sorted(j_sequence):
            order_changed = True
            details.append(f"sentence order changed: transcript sentence order {[j + 1 for j in j_sequence]}")
    if order_changed:
        flags.append("changed_order")

    return flags, details


def ear_cell(model_key, case_id, form_id, repeat):
    key = (model_key, case_id, form_id)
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


def save_audio(stored, stamp, index, model_key, case_id, form_id, repeat):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    path = RAW_DIR / (
        f"skips_{stamp}_{index:03d}_{model_key}_{case_id}_{form_id}_{rid}_r{repeat}.wav"
    )
    path.write_bytes(data)
    return path


def measure_row(index, model_entry, actual_model, case, form, repeat, stamp,
                model_id, api_key, calls):
    text = form_text(case, form)
    cached_path = cache_path_for(model_entry, actual_model, text, repeat)
    if not cached_path.exists():
        if calls["tts"] >= HARD_MAX_TTS_CALLS or calls["chars"] + len(text) > HARD_MAX_CHARS:
            return {
                "model_key": model_entry["key"], "case_id": case["id"],
                "form_id": form["id"], "input": text, "chars": len(text),
                "repeat": repeat, "skipped": "hard limit reached",
            }
    stored = rest_call_for(model_entry, actual_model,
                           f"skips_{model_entry['key']}_{case['id']}_{form['id']}",
                           text, repeat, model_id, api_key)
    if not stored.get("cached"):
        calls["tts"] += 1
        calls["chars"] += len(text)
    else:
        calls["cached"] += 1
    path = save_audio(stored, stamp, index, model_entry["key"], case["id"], form["id"], repeat)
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
        "form_id": form["id"],
        "input": text,
        "plain_text": case["text"],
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
    total = 0
    for entry in MODELS:
        forms = [f for f in FORMS if f["id"] in entry["form_ids"]]
        for case in CASES:
            for form in forms:
                total += len(form_text(case, form)) * REPEATS
    return total


def total_calls():
    return sum(len(entry["form_ids"]) for entry in MODELS) * len(CASES) * REPEATS


def plan_text():
    env_model_id, _ = env_values()
    calls = total_calls()
    chars = total_chars()
    cached = 0
    new_chars = 0
    for entry in MODELS:
        actual = env_model_id if entry["key"] == "latest" else entry["model"]
        forms = [f for f in FORMS if f["id"] in entry["form_ids"]]
        for case in CASES:
            for form in forms:
                text = form_text(case, form)
                for repeat in range(1, REPEATS + 1):
                    if cache_path_for(entry, actual, text, repeat).exists():
                        cached += 1
                    else:
                        new_chars += len(text)
    new_calls = calls - cached
    tts_cost = sum(
        sum(len(form_text(case, form)) for case in CASES
            for form in FORMS if form["id"] in entry["form_ids"]) * REPEATS
        for entry in MODELS
    ) / 1000.0 * V4_FLASH_RATE
    stt_cost = calls * STT_ASSUMED_SECONDS / 60.0 * STT_RATE_PER_MIN
    lines = [
        f"Language: {LANGUAGE}. Repeats per input per form: {REPEATS}.",
        "Models, voices and docs:",
    ]
    for entry in MODELS:
        lines.append(f"  - {entry['label']}: speaker {entry['speaker']}; {entry['note']}")
        lines.append(f"    forms: {', '.join(entry['form_ids'])}")
    lines += ["", f"Inputs: {len(CASES)} announcements:"]
    for case in CASES:
        n_nahi = strip_tags(case["text"]).count("नहीं")
        lines.append(
            f"  {case['id']} ({case['note']}, {len(case['text'])} chars, नहीं x{n_nahi}): "
            f"{case['text']}"
        )
    lines += [
        "",
        "Forms: plain; <whisper> before the text; <shout> before the text; "
        "[LAUGH] between the middle sentences; [CRY] between the middle sentences.",
        f"Plan: {calls} TTS calls + up to {calls} Saaras calls, {chars} TTS input chars.",
        f"Cache: {cached} TTS call(s) already cached, so up to {new_calls} new TTS calls "
        f"+ {new_calls} new Saaras calls, {new_chars} new TTS input chars.",
        f"Hard limit: {HARD_MAX_TTS_CALLS} TTS calls and {HARD_MAX_CHARS} TTS input chars; "
        "this plan is under both.",
        "Estimated credits (pay-as-you-go, public prices):",
        f"  TTS: ₹{tts_cost:.2f} (bulbul:v4-flash ₹{V4_FLASH_RATE:.2f} per 1,000 chars; the "
        "latest model is estimated at the v4 Flash rate because its public rate is not listed).",
        f"  Saaras: about ₹{stt_cost:.2f} if each clip averages {STT_ASSUMED_SECONDS:.0f} s "
        f"(₹{STT_RATE_PER_MIN:.2f} per minute, billed per second).",
        f"  Total estimate: about ₹{tts_cost + stt_cost:.2f} (plus GST; actual audio lengths "
        "may differ).",
        "Detector compares every transcript with the plain announcement text (tags stripped) "
        "and flags only missing_sentence, repeated_sentence, lost_nahi and changed_order. "
        "Spelling variants are ignored. All clips stay suspects. Warnings are recorded for "
        "every clip.",
        "Every flagged clip (all repeats) is copied to data/raw/listen/skips/.",
        "If a model rejects a request with HTTP 400 or 422, the run stops and shows the "
        "error. No findings written.",
    ]
    if calls > HARD_MAX_TTS_CALLS or chars > HARD_MAX_CHARS:
        raise RuntimeError("Plan is over the hard limit.")
    return "\n".join(lines)


def apply_detector(run):
    """Recompute flags from transcripts and copy every flagged clip."""
    LISTEN_DIR.mkdir(parents=True, exist_ok=True)
    for model in run["models"]:
        for case in model["cases"]:
            for row in case["rows"]:
                row["flags"] = []
                row["details"] = []
                row["flagged"] = False
                row["listen_copy"] = None
                if row.get("skipped"):
                    continue
                if row.get("transcript") is not None:
                    flags, details = analyze(row["plain_text"], row["transcript"])
                    row["flags"] = flags
                    row["details"] = details
                    row["flagged"] = bool(flags)
                if row["flagged"] and row.get("audio_file"):
                    src = RAW_DIR / row["audio_file"]
                    dest = LISTEN_DIR / (
                        f"{model['key']}_{case['id']}_{row['form_id']}_r{row['repeat']}.wav"
                    )
                    if src.is_file():
                        shutil.copyfile(src, dest)
                        row["listen_copy"] = f"data/raw/listen/skips/{dest.name}"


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
        "# Skip hunt: skipped, repeated or reordered words in Hindi announcements (suspect)",
        "",
        f"Run (UTC): {run['timestamp_utc']}. Models: {LATEST_PUBLIC} and bulbul:v4-flash. "
        f"Language: {LANGUAGE}.",
        f"Inputs: {len(CASES)} announcements. Forms: plain, <whisper>, <shout>, [LAUGH] "
        "mid-text, [CRY] mid-text on the latest model; plain only on bulbul:v4-flash. "
        f"Repeats per input per form: {REPEATS}.",
        "",
        "Status: ALL clips are SUSPECT. No person has listened to any clip. A flag is a "
        "possible skip, repeat or reorder seen in the Saaras transcript, not a confirmed bug.",
        "",
        "## Voices",
        "",
        "- latest (sarvam-latest-tts): `simran_hi_narration`",
        "- bulbul:v4-flash: `simran_hi_narration`",
        "",
        "## Method",
        "",
        "- Each case is a short Hindi announcement: a train notice, a platform safety "
        "warning, a bank alert, a list of near-identical token lines, a weather notice and a "
        "school notice. Several sentences contain `नहीं`.",
        "- Latest model forms: plain text; `<whisper>` before the text; `<shout>` before the "
        "text; `[LAUGH]` inserted between the middle sentences; `[CRY]` inserted between the "
        "middle sentences.",
        "- bulbul:v4-flash: plain only. The public docs (best practices, REST reference, "
        "overview) do not list emotion tags or sound tags for v4 Flash, so no tags were sent "
        "to it. The latest model's private notes list these tags.",
        f"- Each input runs {REPEATS} times on each form. Each clip: one REST TTS call, then "
        "one Saaras (saaras:v4, hi-IN, mode transcribe) call. All responses are cached by "
        "the full request and repeat number.",
        "- The detector compares each transcript with the plain announcement text (tags "
        "stripped). Spelling variants are ignored: nukta is removed, chandrabindu becomes "
        "anusvara, `ॉ` becomes `ा`, a final `ें` becomes `े`, "
        "`नही`/`नाही`/`नहिं` count as `नहीं`, `ये` counts as `यह`, and "
        "`बिलकुल`/`बिल्कुल` count as the same word. Devanagari digits become ASCII digits; "
        "punctuation is dropped; stray spoken tag words (whisper, shout, laugh, cry) are "
        "ignored.",
        "- Number words and digits are compared by value with the shared number parser: "
        "`एक सौ एक` and `101` become the same token, `दो हज़ार` and `2000` become the same "
        "token.",
        "- Expected sentences are split on `।`, `.`, `!` and `?`. Transcript sentences are "
        "split on the same marks and on `,`, `;` and `:` (Saaras sometimes joins two "
        "sentences with a comma). A transcript sentence that holds several expected "
        "sentences is split at the expected sentences when at least 60% of its words are "
        "covered. A transcript sentence matches an "
        f"expected sentence when word similarity is at least {MATCH_MIN}. Flags: "
        "`missing_sentence` (no transcript sentence matches an expected sentence); "
        "`repeated_sentence` (an expected sentence is matched more than once, or an extra "
        f"transcript sentence matches one at {MATCH_REPEAT} or more); `lost_nahi` (fewer "
        "`नहीं` in the transcript than in the input, overall or in a matched sentence); "
        "`changed_order` (the same words in a different order within a sentence, or matched "
        "sentences in a different order). No other difference is flagged.",
        "- Warnings from the TTS response are recorded for every clip.",
        "- Every flagged clip (all repeats) is copied to `data/raw/listen/skips/`.",
        "",
        "## Inputs",
        "",
    ]
    for case in CASES:
        lines.append(
            f"- `{case['id']}` ({case['note']}, {len(case['text'])} chars, `नहीं` x"
            f"{strip_tags(case['text']).count('नहीं')}): {case['text']}"
        )
    lines += [
        "",
        "## Summary by model and form",
        "",
        "| model | form | clips flagged | flags seen | warnings (per clip) | "
        "confirmed by ear (repeat 1) |",
        "|---|---|---|---|---|---|",
    ]
    for model in run["models"]:
        for form in FORMS:
            rows = [
                r for m in model["cases"] for r in m["rows"]
                if r.get("form_id") == form["id"] and not r.get("skipped")
            ]
            if not rows:
                continue
            flagged = [r for r in rows if r.get("flagged")]
            flag_names = sorted({f for r in flagged for f in r["flags"]})
            ear_count = sum(
                1 for m in model["cases"]
                if (model["key"], m["id"], form["id"]) in EAR_HEARD
            )
            ear = f"{ear_count} of {len(rows)}"
            lines.append(
                f"| {model['label']} | {form['id']} | {len(flagged)} of {len(rows)} | "
                f"{', '.join(flag_names) or '(none)'} | {warning_counts(rows)} | {ear} |"
            )
    lines.append("")

    for model in run["models"]:
        lines += [
            f"## {model['label']} ({model['speaker']})",
            "",
        ]
        for case in model["cases"]:
            rows = [r for r in case["rows"] if not r.get("skipped")]
            flagged = [r for r in rows if r.get("flagged")]
            lines += [
                f"### {case['id']} ({case['note']})",
                "",
                f"Plain text ({len(case['text'])} chars): {case['text']}",
                "",
                f"Flagged: {len(flagged)} of {len(rows)}.",
                "",
                "| form | repeat | input | transcript | flags | details | ear check | "
                "warnings | TTS request_id | STT request_id | audio | copied to |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|",
            ]
            for row in case["rows"]:
                if row.get("skipped"):
                    lines.append(
                        f"| {row['form_id']} | {row['repeat']} | `{cell(row['input'])}` | "
                        "skipped | - | - | - | - | - | - | - | - |"
                    )
                    continue
                warns = f"`{json.dumps(row.get('warnings'), ensure_ascii=False)}`"
                ear = ear_cell(model["key"], case["id"], row["form_id"], row["repeat"])
                if row.get("status_code") != 200 or row.get("transcript") is None:
                    stt = row.get("stt") or {}
                    stt_id = stt.get("request_id") or (
                        f"error: {stt.get('error')}" if "error" in stt else "-"
                    )
                    lines.append(
                        f"| {row['form_id']} | {row['repeat']} | `{cell(row['input'])}` | "
                        f"no transcript (HTTP {row.get('status_code')}: {cell(row.get('error'))}) | "
                        f"- | - | {ear} | {warns} | "
                        f"{row.get('request_id') or '-'} | {cell(stt_id)} | - | - |"
                    )
                    continue
                stt = row.get("stt") or {}
                stt_id = stt.get("request_id") or ("error" if "error" in stt else "-")
                audio = f"`data/raw/{row['audio_file']}`" if row.get("audio_file") else "-"
                copied = f"`{row['listen_copy']}`" if row.get("listen_copy") else "-"
                flags = ", ".join(row["flags"]) or "(none)"
                details = "; ".join(row["details"]) or "-"
                lines.append(
                    f"| {row['form_id']} | {row['repeat']} | `{cell(row['input'])}` | "
                    f"`{cell(row['transcript'])}` | {flags} | {cell(details)} | {ear} | "
                    f"{warns} | {row.get('request_id') or '-'} | {stt_id} | {audio} | {copied} |"
                )
            lines.append("")

    total_rows = sum(
        len(case["rows"]) for model in run["models"] for case in model["cases"]
    )
    flagged_total = sum(
        1 for model in run["models"] for case in model["cases"]
        for row in case["rows"] if row.get("flagged")
    )
    lines += [
        "## Calls and credits",
        "",
        f"- New TTS calls this run: {calls.get('tts', 0)}. TTS input chars: "
        f"{calls.get('chars', 0)}. Cached TTS calls reused: {calls.get('cached', 0)}.",
        f"- Saaras calls: one per transcribed clip, up to {total_calls()}.",
        "- Estimated credits: TTS ₹2.00 per 1,000 chars for bulbul:v4-flash (public "
        "pay-as-you-go price). The latest model was estimated at the v4 Flash rate because "
        "its public rate is not listed. Saaras was estimated at ₹0.49 per minute and 8 s per "
        "clip. Actual billing was not checked.",
        "",
        "## Open questions",
        "",
        "- Every clip in this run is a suspect: no person has listened to any clip.",
        f"- Flagged clips: {flagged_total} of {total_rows}. A zero flag means every transcript "
        "matched the plain text on sentences, `नहीं` and word order after the normalization "
        "above; it does not mean the audio itself was perfect.",
        "- Transcripts come from Saaras, which may drop, repeat or reorder words itself; a "
        "flag is a possible change in the transcript, not proof that the audio changed.",
        "- bulbul:v4-flash was tested plain only because its public docs do not list emotion "
        "or sound tags. Tag behavior on v4 Flash is not tested here.",
        "- The detector uses sentence similarity and spelling normalization; a very different "
        "but correct spoken form (for example digits spoken as words in a way that breaks "
        "similarity) could show a false `missing_sentence` flag; listening resolves it.",
        "- Status codes, warnings and transcripts are real responses; audio is in "
        "`data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Test skipped, repeated or reordered words.")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--stamp", default=None,
                        help="Rewrite findings from a saved run JSON (no API calls).")
    args = parser.parse_args()

    env_model_id = os.environ.get("TTS_MODEL_ID")
    if args.stamp:
        raw_path = RAW_DIR / f"skips_run_{args.stamp}.json"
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
            print(f"\n-- {case['id']} ({case['note']}): {case['text']} --")
            for form in FORMS:
                if form["id"] not in entry["form_ids"]:
                    continue
                for repeat in range(1, REPEATS + 1):
                    index += 1
                    row = measure_row(index, entry, actual_model, case, form, repeat,
                                      stamp, model_id, api_key, calls)
                    rows.append(row)
                    if row.get("skipped"):
                        print(f"  {form['id']} r{repeat}: skipped ({row['skipped']})")
                    else:
                        print(
                            f"  {form['id']} r{repeat}: status={row['status_code']} "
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
                "text": case["text"],
                "rows": rows,
            })
        run["models"].append(model_entry)

    write_findings(run, model_id)
    flagged = [
        (model["key"], case["id"], row["form_id"], row["repeat"], row["flags"])
        for model in run["models"] for case in model["cases"]
        for row in case["rows"] if row.get("flagged")
    ]
    print(f"\nNew TTS calls: {calls['tts']}, TTS input chars: {calls['chars']}, "
          f"cached: {calls['cached']}")
    print(f"Flagged clips: {len(flagged)}")
    for model_key, case_id, form_id, repeat, flags in flagged:
        print(f"  {model_key} {case_id} {form_id} r{repeat}: {', '.join(flags)}")
    raw_path = RAW_DIR / f"skips_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id),
                        encoding="utf-8")
    print(f"Run data: {raw_path}")
    print(f"Findings saved to: {FINDINGS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
