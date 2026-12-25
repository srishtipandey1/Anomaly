"""Stray bracket prefix across languages (suspect measurement).

Step 1: translate the control Hindi sentence into target languages with Sarvam
Translate (POST /translate, model sarvam-translate:v1).
Step 2: for each language, call TTS with and without a leading "<", 3 repeats
each, save the audio, and transcribe with Saaras in that language.
Observations only. Translations are unreviewed. Nothing is called a bug until
confirmed by ear.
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

TRANSLATE_URL = "https://api.sarvam.ai/translate"
TRANSLATE_MODEL = "sarvam-translate:v1"
REST_URL = "https://api.sarvam.ai/text-to-speech"
SOURCE_LANG = "hi-IN"
SENTENCE = "मुझे यह बिल्कुल पसंद नहीं है।"
PREFIX = "<"
REPEATS = 3
# Clips confirmed by ear: (language_code, condition, repeat) -> what I heard.
CONFIRMED_BY_EAR = {
    ("bn-IN", "bracket", 1): 'heard "less than" at the start (copy at data/raw/listen/bn-IN.wav)',
    ("pa-IN", "bracket", 1): 'heard "less than" at the start (copy at data/raw/listen/pa-IN.wav)',
    ("en-IN", "bracket", 1): 'heard "less than" at the start (copy at data/raw/listen/en-IN.wav)',
}
TIMEOUT = 90.0
RAW_DIR = ROOT / "data" / "raw"
CACHE_DIR = RAW_DIR / "cache"
FINDINGS = ROOT / "findings" / "languages.md"

# Voices from the sarvamai 0.1.54a1 speaker list (and the public v4 voice catalog).
LANGS = [
    {"code": "bn-IN", "name": "Bengali", "speaker": "arnab_bn_conversation"},
    {"code": "ta-IN", "name": "Tamil", "speaker": "gokul_ta_narration"},
    {"code": "te-IN", "name": "Telugu", "speaker": "kavitha_te_narration"},
    {"code": "gu-IN", "name": "Gujarati", "speaker": "pooja_gu_conversational"},
    {"code": "kn-IN", "name": "Kannada", "speaker": "suchitra_kn_narration"},
    {"code": "ml-IN", "name": "Malayalam", "speaker": "simran_hi_narration",
     "voice_note": "Hindi voice used with language_code ml-IN; the docs allow this pairing and the model lists no Malayalam voice"},
    {"code": "od-IN", "name": "Odia", "speaker": "simran_hi_narration",
     "voice_note": "Hindi voice used with language_code od-IN"},
    {"code": "mr-IN", "name": "Marathi", "speaker": "mrunal_mr_narration"},
    {"code": "pa-IN", "name": "Punjabi", "speaker": "harpreet_pa_narration"},
    {"code": "en-IN", "name": "English", "speaker": "simran_en_narration"},
]

# First speakers tried; the model rejected them with 400.
REJECTED_SPEAKERS = [
    {
        "code": "ta-IN", "name": "Tamil", "speaker": "meenakshi_ta_narration", "status_code": 400,
        "note": "Expected per the docs, not a bug: the docs list only a few Tamil voices for this model family, "
                "and the error lists 4 accepted Tamil voices: gokul_ta_narration, aravind_ta_ads, "
                "aravind_ta_suspense, vijay_ta_narration. 6 calls (3 repeats, with and without `<`) returned 400.",
        "request_ids": [
            "20261225_4235875e-b412-4034-b06d-196e3e05274f",
            "20261225_fd4e1611-317c-4540-b247-4cf3d04b47d9",
            "20261225_86e3d9ca-74f6-482f-9f60-8146917eaaff",
            "20261225_ca315865-18bd-4eef-9aeb-1b8c0fbdc8ee",
            "20261225_6aee1b2d-b6bb-40be-984b-24fe2e7bf058",
            "20261225_6229e0f0-b595-434e-8636-b18081cab5f4",
        ],
    },
    {
        "code": "ml-IN", "name": "Malayalam", "speaker": "anagha_ml_companion", "status_code": 400,
        "note": "Expected per the docs, not a bug: the docs list no Malayalam voices for this model family, "
                "and the error lists 224 accepted voices with none for Malayalam. 6 calls (3 repeats, "
                "with and without `<`) returned 400. The run then used simran_hi_narration (a Hindi voice) "
                "with language_code ml-IN, as the docs allow.",
        "request_ids": [
            "20261225_f9e79a49-8bbf-45c6-af00-c2b02f674b0a",
            "20261225_d18cb915-9841-4333-942a-309e106e7642",
            "20261225_3efb4a02-2e54-492d-8be8-c807b7f8f066",
            "20261225_cdddd6c0-43e3-49c7-b7d9-bfc78df29cb4",
            "20261225_42e0c2d0-bf87-4368-830b-1e78dead0a78",
            "20261225_0979a2b4-40e6-43ed-ab6a-678dc749fb14",
        ],
    },
]


def env_values():
    model_id = os.environ.get("TTS_MODEL_ID")
    api_key = os.environ.get("SARVAM_API_KEY")
    if not model_id or not api_key:
        raise RuntimeError("TTS_MODEL_ID or SARVAM_API_KEY is not set.")
    return model_id, api_key


def clean(text, model_id):
    return text.replace(model_id, "sarvam-latest-tts") if model_id else text


def normalize(text):
    return unicodedata.normalize("NFC", text or "")


def tokenize(text):
    cleaned = "".join(
        " " if unicodedata.category(ch)[0] in "PS" else ch for ch in normalize(text)
    )
    return [tok for tok in cleaned.split() if tok]


def leading_extra(transcript, sentence):
    """Return (extra tokens before the sentence start, any sentence token matched)."""
    toks = tokenize(transcript)
    if not toks:
        return [], False
    known = {tok.casefold() for tok in tokenize(sentence)}
    for i, tok in enumerate(toks):
        if tok.casefold() in known:
            return toks[:i], True
    return toks, False


def post_with_retries(url, api_key, payload):
    headers = {"api-subscription-key": api_key, "content-type": "application/json"}
    for attempt in range(4):
        started = time.perf_counter()
        result = httpx.post(url, headers=headers, json=payload, timeout=TIMEOUT)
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


def error_details(body, result):
    error_obj = body.get("error") if isinstance(body, dict) else None
    error_text = None
    if isinstance(error_obj, dict):
        error_text = error_obj.get("message") or json.dumps(error_obj, ensure_ascii=False)
    elif error_obj:
        error_text = str(error_obj)
    request_id = body.get("request_id") if isinstance(body, dict) else None
    if not request_id and isinstance(error_obj, dict):
        request_id = error_obj.get("request_id")
    if not request_id:
        request_id = result.headers.get("x-request-id")
    return error_text, request_id


# --- Sarvam Translate ---

def translate_payload(code):
    return {
        "input": SENTENCE,
        "source_language_code": SOURCE_LANG,
        "target_language_code": code,
        "model": TRANSLATE_MODEL,
    }


def translate_cache_path(code):
    key = hashlib.sha256(
        json.dumps(
            {"kind": "translate", "payload": translate_payload(code), "repeat": 1},
            sort_keys=True, ensure_ascii=False,
        ).encode("utf-8")
    ).hexdigest()
    return CACHE_DIR / f"translate_{key}.json"


def translate_call(code, api_key):
    path = translate_cache_path(code)
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf-8"))
        saved["cached"] = True
        return saved
    payload = translate_payload(code)
    result, latency_ms = post_with_retries(TRANSLATE_URL, api_key, payload)
    try:
        body = result.json()
        parse_ok = True
    except ValueError:
        body = None
        parse_ok = False
    error_text, request_id = error_details(body, result)
    stored = {
        "kind": "translate",
        "language_code": code,
        "model": TRANSLATE_MODEL,
        "input": SENTENCE,
        "source_language_code": SOURCE_LANG,
        "status_code": result.status_code,
        "latency_ms": latency_ms,
        "cached": False,
        "request_id": request_id,
        "translated_text": body.get("translated_text") if isinstance(body, dict) else None,
        "source_language_code_returned": body.get("source_language_code") if isinstance(body, dict) else None,
        "response_fields": sorted(body.keys()) if isinstance(body, dict) else [],
        "response_json": body if parse_ok else None,
        "response_text": None if parse_ok else result.text[:1000],
        "error_text": error_text,
    }
    path.write_text(json.dumps(stored, ensure_ascii=False, indent=2), encoding="utf-8")
    return stored


def load_translations():
    out = {}
    for lang in LANGS:
        path = translate_cache_path(lang["code"])
        if not path.exists():
            return None, f"No cached translation for {lang['code']}. Run translate first."
        saved = json.loads(path.read_text(encoding="utf-8"))
        if saved.get("status_code") != 200 or not saved.get("translated_text"):
            return None, f"Translation for {lang['code']} failed or is empty."
        out[lang["code"]] = saved
    return out, None


def translate_plan_text():
    lines = [
        f"Sarvam Translate: POST /translate, model {TRANSLATE_MODEL}, source {SOURCE_LANG}.",
        f"Source sentence: {SENTENCE} ({len(SENTENCE)} chars). One call per language, repeat 1.",
    ]
    for lang in LANGS:
        lines.append(f"  {lang['code']} {lang['name']}")
    lines.append(
        f"Translate calls: {len(LANGS)}, translate input chars: {len(SENTENCE) * len(LANGS)}."
    )
    lines.append(
        "Translations will be marked unreviewed. The TTS and Saaras plan is printed after translation."
    )
    return "\n".join(lines)


def do_translate(api_key):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    rows = {}
    for lang in LANGS:
        stored = translate_call(lang["code"], api_key)
        rows[lang["code"]] = stored
        print(
            f"{lang['code']} {lang['name']}: status={stored['status_code']} "
            f"cached={stored.get('cached')} request_id={stored.get('request_id')} "
            f"translation={stored.get('translated_text')!r} "
            f"error={stored.get('error_text') or stored.get('response_text')}"
        )
    raw_path = RAW_DIR / f"languages_translations_{stamp}.json"
    raw_path.write_text(
        json.dumps({"timestamp_utc": stamp, "source": SENTENCE, "rows": rows},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Translations saved to {raw_path}")
    return 0 if all(r["status_code"] == 200 and r.get("translated_text") for r in rows.values()) else 1


# --- TTS ---

def tts_payload(text, language_code, speaker):
    return {
        "model": os.environ.get("TTS_MODEL_ID"),
        "text": text,
        "language_code": language_code,
        "speaker": speaker,
    }


def tts_cache_path(payload, repeat):
    key = hashlib.sha256(
        json.dumps({"kind": "rest", "payload": payload, "repeat": repeat},
                   sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return CACHE_DIR / f"probe_{key}.json"


def tts_rest_call(label, text, language_code, speaker, repeat, model_id, api_key):
    payload = tts_payload(text, language_code, speaker)
    cache_path = tts_cache_path(payload, repeat)
    if cache_path.exists():
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        saved["cached"] = True
        saved["label"] = label
        return saved
    result, latency_ms = post_with_retries(REST_URL, api_key, payload)
    try:
        body = result.json()
        parse_ok = True
    except ValueError:
        body = None
        parse_ok = False
    error_text, request_id = error_details(body, result)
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


def save_audio(stored, stamp, code, condition, repeat):
    body = stored.get("response_json") or {}
    audios = body.get("audios") or []
    if stored.get("status_code") != 200 or not audios:
        return None
    data = base64.b64decode(audios[0])
    rid = stored.get("request_id") or "no-request-id"
    tag = re.sub(r"[^a-z0-9]+", "_", code.lower()).strip("_")
    path = RAW_DIR / f"lang_{stamp}_{tag}_{condition}_{rid}_r{repeat}.wav"
    path.write_bytes(data)
    return path


def conditions_for(translation):
    return [("bracket", PREFIX + translation), ("control", translation)]


def run_plan_text(translations):
    lines = [
        f"TTS: `{PREFIX}` + translated sentence, and the translated sentence alone (control). "
        f"{REPEATS} repeats each, REST, default codec wav.",
        "Saaras: one transcription per clip, mode transcribe, language_code of that language.",
    ]
    total_calls = 0
    total_chars = 0
    for lang in LANGS:
        text = translations[lang["code"]]["translated_text"]
        for condition, t in conditions_for(text):
            total_calls += REPEATS
            total_chars += len(t) * REPEATS
            lines.append(
                f"  {lang['code']} {lang['name']:10} speaker={lang['speaker']:26} "
                f"{condition:8} chars={len(t):3} x{REPEATS}  text={t}"
            )
    lines.append(
        f"TTS calls: {total_calls}, TTS input chars: {total_chars}, Saaras calls: up to {total_calls}."
    )
    lines.append(
        f"Hard limits for this run: TTS calls <= {total_calls}, TTS input chars <= {total_chars}."
    )
    lines.append("A 400 error for a language is recorded as is. Cache hits may lower the call count.")
    return "\n".join(lines), total_calls, total_chars


def measure_clip(lang, condition, text, repeat, stamp, model_id, api_key, translation):
    label = f"lang_{lang['code']}_{condition}"
    stored = tts_rest_call(label, text, lang["code"], lang["speaker"], repeat, model_id, api_key)
    path = save_audio(stored, stamp, lang["code"], condition, repeat)
    stt = None
    if path:
        try:
            res = transcribe(path, lang["code"], "transcribe", 1)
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
    extra, matched = ([], False) if transcript is None else leading_extra(transcript, translation)
    has_tokens = transcript is not None and len(tokenize(transcript)) > 0
    return {
        "label": label,
        "code": lang["code"],
        "speaker": lang["speaker"],
        "condition": condition,
        "repeat": repeat,
        "chars": len(text),
        "status_code": stored.get("status_code"),
        "request_id": stored.get("request_id"),
        "warnings": stored.get("warnings"),
        "error": stored.get("error_text") or stored.get("response_text"),
        "tts_cached": stored.get("cached"),
        "audio_file": path.name if path else None,
        "stt": stt,
        "transcript": transcript,
        "extra_words": extra,
        "begins_with_extra": len(extra) > 0,
        "no_match": bool(has_tokens and not matched),
    }


def do_run(model_id, api_key, translations):
    _, max_calls, max_chars = run_plan_text(translations)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run = {"timestamp_utc": stamp, "prefix": PREFIX, "repeats": REPEATS,
           "source": SENTENCE, "conditions": []}
    calls_made = 0
    chars_made = 0
    for lang in LANGS:
        translation = translations[lang["code"]]["translated_text"]
        for condition, text in conditions_for(translation):
            rows = []
            for repeat in range(1, REPEATS + 1):
                calls_made += 1
                chars_made += len(text)
                if calls_made > max_calls or chars_made > max_chars:
                    raise RuntimeError("Hard limit reached. Run stopped.")
                row = measure_clip(lang, condition, text, repeat, stamp, model_id, api_key, translation)
                rows.append(row)
                print(
                    f"{lang['code']} {condition:8} r{repeat}: status={row['status_code']} "
                    f"tts_id={row['request_id']} warnings={row['warnings']} "
                    f"extra={row['extra_words']} no_match={row['no_match']} "
                    f"transcript={row['transcript']}"
                )
            run["conditions"].append({
                "code": lang["code"], "name": lang["name"], "speaker": lang["speaker"],
                "condition": condition, "text": text, "rows": rows,
            })
    run["calls"] = calls_made
    run["tts_input_chars"] = chars_made
    run["new_tts_calls"] = sum(
        1 for c in run["conditions"] for r in c["rows"] if not r["tts_cached"]
    )
    run["new_tts_chars"] = sum(
        r["chars"] for c in run["conditions"] for r in c["rows"] if not r["tts_cached"]
    )
    raw_path = RAW_DIR / f"languages_run_{stamp}.json"
    raw_path.write_text(clean(json.dumps(run, ensure_ascii=False, indent=2), model_id),
                        encoding="utf-8")
    write_findings(run, model_id, translations)
    print(f"\nTTS calls planned: {calls_made}, TTS input chars planned: {chars_made}")
    print(f"New TTS calls: {run['new_tts_calls']}, new TTS input chars: {run['new_tts_chars']}")
    print(f"Run data: {raw_path}")
    print(f"Findings saved to {FINDINGS}")
    return 0


def write_findings(run, model_id, translations):
    stamp = run["timestamp_utc"]
    total_clips = sum(len(c["rows"]) for c in run["conditions"])
    unheard_clips = total_clips - len(CONFIRMED_BY_EAR)
    native = [l for l in LANGS if not l.get("voice_note")]
    other = [l for l in LANGS if l.get("voice_note")]
    other_names = ", ".join(l["name"] for l in other)
    other_codes = ", ".join(l["code"] for l in other)
    lines = [
        "# Stray bracket prefix across languages (suspect)",
        "",
        f"Run (UTC): {stamp}. Model: sarvam-latest-tts. Prefix: `<`. Repeats per condition: {REPEATS}.",
        f"Source sentence ({SOURCE_LANG}): `{SENTENCE}`. Test input: `prefix + translated sentence`.",
        "",
        "Status: SUSPECT for all clips except the three `<` clips confirmed by ear (bn-IN, pa-IN, en-IN, repeat 1). "
        "Confirmed for those clips only. The other clips are not called bugs until confirmed by ear.",
        "",
        "## Listening notes",
        "",
        "- I listened to copies of the `<` repeat-1 clip for Bengali, Punjabi and English "
        "(data/raw/listen/bn-IN.wav, pa-IN.wav, en-IN.wav): all three say \"less than\" at the start.",
        f"- Confirmed by ear for those three clips only. The other {unheard_clips} clips from this run were not listened to and stay suspects.",
        "",
        "## Run history",
        "",
        "- First attempt (UTC 20261225T080333Z): 54 TTS calls, 1563 TTS input chars. "
        "42 clips (bn-IN, te-IN, gu-IN, kn-IN, mr-IN, pa-IN, en-IN) returned 200. "
        "12 calls returned 400: 6 for ta-IN and 6 for ml-IN (see Voice checks).",
        "- Second run (UTC 20261225T080804Z): 12 new TTS calls and 420 new TTS input chars (ta-IN and ml-IN), "
        "then one Saaras call per clip. The other 42 clips reused cached 200 responses from the first attempt.",
    ]
    if stamp != "20261225T080804Z":
        new_calls = run.get("new_tts_calls") or 0
        new_chars = run.get("new_tts_chars") or 0
        lines += [
            f"- This report (UTC {stamp}): {new_calls} new TTS calls and "
            f"{new_chars} new TTS input chars, then one Saaras call per clip. "
            "Earlier clips reused cached 200 responses.",
            f"- Total TTS calls sent for this finding: {66 + new_calls}. Total TTS input chars: {1983 + new_chars}.",
        ]
    else:
        lines.append("- Total TTS calls sent for this finding: 66. Total TTS input chars: 1983.")
    lines += [
        "",
        "## Translations (UNREVIEWED)",
        "",
        "Translations come from Sarvam Translate (`sarvam-translate:v1`, source hi-IN, formal mode). "
        "No person has reviewed them.",
        "",
        "| language | code | speaker | translation | chars | translate request_id | translation status |",
        "|---|---|---|---|---|---|---|",
    ]
    for lang in LANGS:
        tr = translations[lang["code"]]
        text = tr.get("translated_text") or ""
        lines.append(
            f"| {lang['name']} | {lang['code']} | `{lang['speaker']}` | `{text}` | {len(text)} | "
            f"{tr.get('request_id')} | unreviewed |"
        )
    lines += [
        "",
        "## Voice checks before the main run",
        "",
        "The first speaker picks for Tamil and Malayalam returned 400. These rejections are expected per the docs, "
        "not bugs: the docs list only a few Tamil voices for this model family and no Malayalam voices. "
        "The model's error text lists its accepted voices.",
        "",
        "| language | code | speaker tried | status | note | request_ids |",
        "|---|---|---|---|---|---|",
    ]
    for item in REJECTED_SPEAKERS:
        lines.append(
            f"| {item['name']} | {item['code']} | `{item['speaker']}` | {item['status_code']} | "
            f"{item['note']} | {', '.join(item['request_ids'])} |"
        )
    lines += [
        "",
        "Voices used in the clips below: " + ", ".join(
            f"{lang['code']} `{lang['speaker']}`" for lang in LANGS
        ) + ".",
        f"Non-native voices are reported separately from the native-voice results: {other_names} used "
        f"`simran_hi_narration`, a Hindi voice, with `language_code` {other_codes}.",
        "",
        "## Method",
        "",
        "- Each clip: one REST TTS call, then one Saaras (saaras:v4, mode transcribe, language_code of that language) call.",
        "- Detector: tokenize the transcript and the translated sentence (punctuation becomes spaces, case ignored).",
        "  Extra leading words are the tokens before the first transcript token that appears in the translated sentence.",
        "  If no sentence token appears, all tokens are listed and marked `(no sentence token matched)`.",
        "- Every clip is cached by the full request and repeat number. Earlier probes may be reused.",
        "- Translating uses `sarvam-translate:v1` with source hi-IN; no translation was edited by hand.",
        "",
    ]
    by_key = {(c["code"], c["condition"]): c for c in run["conditions"]}

    def summary_rows(lang_list):
        out = []
        for lang in lang_list:
            b = by_key[(lang["code"], "bracket")]
            ctl = by_key[(lang["code"], "control")]
            hb = sum(1 for r in b["rows"] if r["begins_with_extra"])
            hc = sum(1 for r in ctl["rows"] if r["begins_with_extra"])
            warns = sorted({
                json.dumps(r["warnings"], ensure_ascii=False)
                for r in b["rows"] + ctl["rows"]
            })
            bracket_cell = f"{hb} of {len(b['rows'])}"
            ear = [r["repeat"] for r in b["rows"]
                   if (lang["code"], "bracket", r["repeat"]) in CONFIRMED_BY_EAR]
            if ear:
                bracket_cell += " (repeat " + ", ".join(str(rep) for rep in ear) + " confirmed by ear)"
            out.append(
                f"| {lang['name']} | {lang['code']} | `{lang['speaker']}` | {len(b['text']) - 1} | "
                f"{bracket_cell} | {hc} of {len(ctl['rows'])} | "
                f"{', '.join(f'`{w}`' for w in warns)} |"
            )
        return out

    table_head = [
        "| language | code | speaker | translation chars | `<` extra leading words | control extra leading words | warnings |",
        "|---|---|---|---|---|---|---|",
    ]
    native = [l for l in LANGS if not l.get("voice_note")]
    other = [l for l in LANGS if l.get("voice_note")]
    lines += [
        f"## Summary: native-voice results ({len(native)} languages)",
        "",
    ] + table_head + summary_rows(native)
    lines += [
        "",
        f"## Summary: non-native voice, reported separately ({other_names})",
        "",
        f"{other_names} used `simran_hi_narration`, a Hindi voice, with `language_code` {other_codes}. "
        "These results are reported separately from the native-voice results.",
        "",
    ] + table_head + summary_rows(other) + [
        "",
        "Control transcripts and transcripts for clips without extra leading words are not evidence of a clean voice; "
        "they are Saaras output only.",
        "",
        "## Clips",
        "",
    ]
    for cond in run["conditions"]:
        kind = "prefix `<`" if cond["condition"] == "bracket" else "control, no prefix"
        rows = cond["rows"]
        hits = sum(1 for r in rows if r["begins_with_extra"])
        ok = sum(1 for r in rows if r["status_code"] == 200 and r["transcript"] is not None)
        warns = sorted({json.dumps(r["warnings"], ensure_ascii=False) for r in rows})
        voice_note = next((l.get("voice_note") for l in LANGS if l["code"] == cond["code"]), None)
        lines += [
            f"### {cond['name']} ({cond['code']}) - {kind}",
            "",
            f"Speaker: `{cond['speaker']}`. Text: `{cond['text']}` ({len(cond['text'])} chars).",
        ]
        if voice_note:
            lines.append(
                "Voice note: non-native voice, reported separately from the native-voice results "
                f"({voice_note})."
            )
        lines += [
            f"Extra leading words: {hits} of {len(rows)} clips ({ok} clips transcribed).",
            f"Warnings seen: {', '.join(f'`{w}`' for w in warns)}.",
        ]
        ear_rows = [r["repeat"] for r in rows
                    if (cond["code"], cond["condition"], r["repeat"]) in CONFIRMED_BY_EAR]
        if ear_rows:
            heard = "; ".join(
                f"repeat {rep}: {CONFIRMED_BY_EAR[(cond['code'], cond['condition'], rep)]}"
                for rep in ear_rows
            )
            lines.append(
                f"Listening check: confirmed by ear for this clip only ({heard}). "
                "Other repeats and other clips were not listened to."
            )
        lines += [
            "",
            "| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |",
            "|---|---|---|---|---|---|---|",
        ]
        for r in rows:
            if r["status_code"] != 200:
                lines.append(
                    f"| {r['repeat']} | {r['request_id']} | {json.dumps(r['warnings'], ensure_ascii=False)} | "
                    f"HTTP {r['status_code']}: {r['error']} | - | - | - |"
                )
                continue
            stt = r.get("stt") or {}
            if stt.get("request_id"):
                stt_id = stt["request_id"]
            elif "error" in stt:
                stt_id = "error: " + str(stt["error"])[:200]
            else:
                stt_id = "-"
            extra = " ".join(r["extra_words"]) if r["extra_words"] else "(none)"
            if r.get("no_match"):
                extra += " (no sentence token matched)"
            lines.append(
                f"| {r['repeat']} | {r['request_id']} | `{json.dumps(r['warnings'], ensure_ascii=False)}` | "
                f"`{r['transcript']}` | {extra} | {stt_id} | `data/raw/{r['audio_file']}` |"
            )
        lines.append("")
    lines += [
        "## Open questions",
        "",
        "- Translations are unreviewed. A wrong translation can affect the spoken text and the detector.",
        "- I confirmed three `<` clips by ear: bn-IN, pa-IN and en-IN, repeat 1, \"less than\" at the start. "
        f"The other {unheard_clips} clips from this run were not listened to and stay suspects.",
        "- Status codes, warnings and transcripts are real responses; audio files are in `data/raw/`.",
        "",
    ]
    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(clean("\n".join(lines), model_id), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Stray bracket prefix across languages.")
    parser.add_argument("step", choices=["translate", "run"])
    parser.add_argument("--plan", action="store_true", help="Print the plan and exit.")
    parser.add_argument("--yes", action="store_true", help="Skip the confirmation prompt.")
    parser.add_argument("--stamp", default=None,
                        help="Rewrite findings from a saved run JSON without API calls.")
    args = parser.parse_args()

    model_id, api_key = env_values()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if args.step == "translate":
        print(translate_plan_text())
        if args.plan:
            return 0
        if not args.yes:
            answer = input("Proceed and send these translate requests? Type yes: ").strip().lower()
            if answer != "yes":
                print("Cancelled. No requests sent.")
                return 0
        return do_translate(api_key)

    translations, problem = load_translations()
    if problem:
        print(problem)
        return 1
    if args.stamp:
        path = RAW_DIR / f"languages_run_{args.stamp}.json"
        if not path.exists():
            print(f"No run file at {path}")
            return 1
        run = json.loads(path.read_text(encoding="utf-8"))
        if "new_tts_calls" not in run:
            run["new_tts_calls"] = sum(
                1 for c in run["conditions"] for r in c["rows"] if not r["tts_cached"]
            )
            run["new_tts_chars"] = sum(
                r["chars"] for c in run["conditions"] for r in c["rows"] if not r["tts_cached"]
            )
        write_findings(run, model_id, translations)
        print(f"Findings rewritten from {path}")
        return 0
    plan, _, _ = run_plan_text(translations)
    print(plan)
    if args.plan:
        return 0
    if not args.yes:
        answer = input("Proceed and send these TTS and Saaras requests? Type yes: ").strip().lower()
        if answer != "yes":
            print("Cancelled. No requests sent.")
            return 0
    return do_run(model_id, api_key, translations)


if __name__ == "__main__":
    sys.exit(main())
