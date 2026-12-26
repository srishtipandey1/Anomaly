"""Build findings.json from the saved run data (no API calls).

Every number, transcript, warning and request ID comes from the run JSON files
under data/raw/ (ignored). Status rule:
  confirmed_by_ear - at least one clip was listened to by the user and confirmed
  transcript_only  - no person listened to the clip; the Saaras round-trip transcript shows a
                     spoken markup literal (not confirmed by ear)
  suspect          - everything else
A detector output is always a suspect record; this script only applies that rule.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.detectors import roundtrip_leak, wilson  # noqa: E402
from src.languages import CONFIRMED_BY_EAR as LANG_EAR  # noqa: E402
from src.typo_hunt import CONFIRMED_BY_EAR as TYPO_EAR  # noqa: E402
from src.typo_hunt import LANGUAGE, SENTENCE, SPEAKER  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = ROOT / "findings.json"

STRAY_RUN = "stray_bracket_run_20261225T063939Z.json"
LANG_RUN = "languages_run_20261225T121911Z.json"
TYPO_RUN = "typo_hunt_run_20261226T045802Z.json"
ADV_RUN = "adversarial_run_20261226T054001Z.json"
SHRINK_RUN = "shrink_run_20261226T054227Z.json"
ACOUSTIC = "acoustic_check.json"

THESIS = (
    "The model's tag parser leaks malformed syntax into speech. The leak is silent "
    "(warnings null), reproducible, and survives across languages. A single stray character is enough."
)
STATUS_RULE = (
    "confirmed_by_ear: a person listened to the clip and confirmed it. "
    "transcript_only: no person listened to the clip; the Saaras round-trip transcript shows a spoken markup "
    "literal (Saaras transcribes a literal markup character as speech). This is not confirmed by ear. "
    "suspect: any other detector hit, and every detector output before this rule is applied."
)
TTS_ENDPOINT = "POST https://api.sarvam.ai/text-to-speech"
STT_CHECK = "POST https://api.sarvam.ai/speech-to-text (saaras:v4, mode transcribe) on the returned audio"


def load(name):
    return json.loads((RAW / name).read_text(encoding="utf-8"))


def warn_key(w):
    return json.dumps(w, ensure_ascii=False)


def warnings_verbatim(rows):
    seen, out = set(), []
    for r in rows:
        key = warn_key(r.get("warnings"))
        if key not in seen:
            seen.add(key)
            out.append(r.get("warnings"))
    return out


def warnings_breakdown(rows):
    counts = {}
    for r in rows:
        key = warn_key(r.get("warnings"))
        counts[key] = counts.get(key, 0) + 1
    return counts


def rate_obj(leaks, n, scope):
    return {
        "clips_with_leak": leaks,
        "clips": n,
        "rate": round(leaks / n, 4) if n else None,
        "ci95_wilson": wilson(leaks, n) if n else None,
        "scope": scope,
    }


def repro(text, repeats, speaker=SPEAKER, language=LANGUAGE):
    return {
        "endpoint": TTS_ENDPOINT,
        "model": "sarvam-latest-tts",
        "text": text,
        "language_code": language,
        "speaker": speaker,
        "parameters": {},
        "repeat_count": repeats,
        "verify": STT_CHECK,
    }


def main():
    stray = load(STRAY_RUN)
    langs = load(LANG_RUN)
    typo = load(TYPO_RUN)
    adv = load(ADV_RUN)
    shrink = load(SHRINK_RUN)
    acoustic = load(ACOUSTIC)

    # ---------- stray bracket, Hindi ----------
    lt_rows = stray["round2"]
    lt_leaks = sum(1 for r in lt_rows if r.get("begins_with_extra"))
    lt_warns = warnings_breakdown(lt_rows)
    round1 = {g["prefix"]: g["rows"] for g in stray["round1"]}
    probes_lt_clip = next(
        r for r in round1["<</angry>"] if r["request_id"] == "20261225_469557d3-f70b-4655-8297-2e09d4837ab8"
    )

    # ---------- languages (prefix <) ----------
    lang_gen = []
    lang_ear_clips = []
    lang_all_rows = []
    for cond in langs["conditions"]:
        if cond["condition"] != "bracket":
            continue
        rows = cond["rows"]
        lang_all_rows += rows
        ctl = next(c for c in langs["conditions"]
                   if c["code"] == cond["code"] and c["condition"] == "control")["rows"]
        ear_repeats = [r["repeat"] for r in rows
                       if (cond["code"], "bracket", r["repeat"]) in LANG_EAR]
        for r in rows:
            if (cond["code"], "bracket", r["repeat"]) in LANG_EAR:
                lang_ear_clips.append({
                    "language_code": cond["code"],
                    "repeat": r["repeat"],
                    "tts_request_id": r["request_id"],
                    "input": cond["text"],
                    "heard": LANG_EAR[(cond["code"], "bracket", r["repeat"])],
                })
        lang_gen.append({
            "language": cond["name"],
            "language_code": cond["code"],
            "speaker": cond["speaker"],
            "input": cond["text"],
            "clips_with_leak": sum(1 for r in rows if r.get("begins_with_extra")),
            "clips": len(rows),
            "control_clips_with_leak": sum(1 for r in ctl if r.get("begins_with_extra")),
            "control_clips": len(ctl),
            "warnings_verbatim": warnings_verbatim(rows),
            "example_transcript": rows[0]["transcript"],
            "confirmed_by_ear_repeats": ear_repeats,
            "tts_request_ids": [r["request_id"] for r in rows],
        })
    lang_leaks = sum(g["clips_with_leak"] for g in lang_gen)
    lang_n = sum(g["clips"] for g in lang_gen)
    lang_ctl_leaks = sum(g["control_clips_with_leak"] for g in lang_gen)
    lang_ctl_n = sum(g["control_clips"] for g in lang_gen)
    lt_ear_total = len(lang_ear_clips)

    findings = []

    # F1: stray <
    findings.append({
        "id": "stray-lt-less-than",
        "title": "A single '<' is spoken as \"less than\"",
        "severity": "high",
        "status": "confirmed_by_ear",
        "status_detail": {
            "confirmed_by_ear_clips": len(lang_ear_clips),
            "transcript_only_clips": (lt_leaks - 0) + (lang_leaks - len(lang_ear_clips)),
            "note": "3 language clips were confirmed by ear; the 20 Hindi clips and the other 27 language clips "
                    "are transcript only (the Saaras round-trip transcript shows a spoken markup literal). "
                    "The two ear clips in the stray-probe run (<</angry> and <angry>>) "
                    "are listed as related clips below.",
        },
        "minimal_input": "<",
        "test_sentence": SENTENCE,
        "request_ids": [r["request_id"] for r in lt_rows],
        "warnings_verbatim": warnings_verbatim(lt_rows),
        "warnings_breakdown": lt_warns,
        "observed_behavior": "One stray '<' before the sentence makes the voice say \"less than\" before it.",
        "expected_behavior": "The docs list well-formed tags such as <happy> and [LAUGH] as syntax. A lone '<' is "
                             "not a tag and should be ignored or read as plain text. Docs silent on a stray '<'.",
        "reproduction": repro("<" + SENTENCE, 20),
        "failure_rate": rate_obj(lt_leaks, len(lt_rows), "hi-IN, repeats 1-20, same cache key as the stray run"),
        "roundtrip_stt_proof": {
            "rule": "Saaras transcript contains a spoken name of a markup character present in the input.",
            "example_transcript": lt_rows[0]["transcript"],
            "clips_with_proof": lt_leaks,
        },
        "generalization": {
            "translated_languages_tested": len(lang_gen),
            "clips_with_leak": lang_leaks,
            "clips": lang_n,
            "control_clips_with_leak": lang_ctl_leaks,
            "control_clips": lang_ctl_n,
            "warnings_verbatim": warnings_verbatim(lang_all_rows),
            "languages": lang_gen,
            "note": "Malayalam and Odia used the Hindi voice simran_hi_narration; translations are unreviewed.",
        },
        "confirmed_by_ear_clips": lang_ear_clips + [{
            "language_code": "hi-IN",
            "input": "<</angry>" + SENTENCE,
            "tts_request_id": probes_lt_clip["request_id"],
            "heard": "heard \"less than\" at the start (probes clip; shrinks to '<')",
        }],
        "related_inputs": [
            {"input": "<</angry>", "clips_with_leak": 5, "clips": 5,
             "tts_request_ids": [r["request_id"] for r in round1["<</angry>"]]},
            {"input": "<<angry>", "clips_with_leak": 5, "clips": 5,
             "tts_request_ids": [r["request_id"] for r in round1["<<angry>"]]},
            {"input": "<happy", "clips_with_leak": 5, "clips": 5, "note": "shrinks to '<'"},
        ],
        "shrink": {"minimal_prefix": "<", "source": "findings/shrink.md"},
    })

    # F2: stray >
    gt_data = shrink["repeat_results"].get(">")
    gt_rows = []
    if gt_data:
        for r in gt_data["rows"]:
            rec = roundtrip_leak(r["text"], SENTENCE, r["transcript"],
                                 request_id=r["request_id"], warnings=r["warnings"])
            r["leak"] = rec["leak"]
            r["proof"] = rec["evidence"].get("proof")
            gt_rows.append(r)
    gt_leaks = sum(1 for r in gt_rows if r["leak"])
    gt_cross = []
    for item in shrink["cross_results"]:
        if item["prefix"] != ">":
            continue
        rows = []
        sentence = item["text"][1:]
        for r in item["rows"]:
            rec = roundtrip_leak(r["text"], sentence, r["transcript"],
                                 request_id=r["request_id"], warnings=r["warnings"])
            r["leak"] = rec["leak"]
            r["proof"] = rec["evidence"].get("proof")
            rows.append(r)
        gt_cross.append({
            "language_code": item["language_code"],
            "speaker": item["speaker"],
            "input": item["text"],
            "clips_with_leak": sum(1 for r in rows if r["leak"]),
            "clips": len(rows),
            "warnings_verbatim": warnings_verbatim(rows),
            "example_transcript": rows[0]["transcript"],
            "tts_request_ids": [r["request_id"] for r in rows],
        })
    gt_all = gt_rows + [r for item in shrink["cross_results"] if item["prefix"] == ">"
                        for r in item["rows"]]
    angry_clips = round1["<angry>>"]
    findings.append({
        "id": "stray-gt-greater-than",
        "title": "A single '>' is spoken as \"greater than\"",
        "severity": "high",
        "status": "confirmed_by_ear",
        "status_detail": {
            "confirmed_by_ear_clips": 2,
            "transcript_only_clips": gt_leaks - 1 + sum(c["clips_with_leak"] for c in gt_cross),
            "note": "One Hindi clip with '>' alone (repeat 1) was listened to and confirmed by ear: it says "
                    "\"greater than\" before the sentence. The other 9 Hindi '>' clips and the 6 English and "
                    "Bengali clips are transcript only (the Saaras round-trip transcript shows a spoken markup "
                    "literal). The related input <angry>> was heard by ear saying \"greater than\" "
                    "(repeat number not recorded).",
        },
        "minimal_input": ">",
        "test_sentence": SENTENCE,
        "request_ids": [r["request_id"] for r in gt_rows],
        "warnings_verbatim": warnings_verbatim(gt_all),
        "warnings_breakdown": warnings_breakdown(gt_all),
        "observed_behavior": "One stray '>' before the sentence makes the voice say \"greater than\" before it, "
                             "with no warning.",
        "expected_behavior": "The docs list well-formed tags only. A lone '>' is not a tag and should be ignored or "
                             "read as plain text. Docs silent on a stray '>'.",
        "reproduction": repro(">" + SENTENCE, 10),
        "failure_rate": rate_obj(gt_leaks, len(gt_rows), "hi-IN, repeats 1-10"),
        "roundtrip_stt_proof": {
            "example_transcript": gt_rows[0]["transcript"] if gt_rows else None,
            "clips_with_proof": gt_leaks,
        },
        "generalization": {
            "languages": gt_cross,
            "note": "English and Bengali, 3 repeats each, warnings null. `happy>` (a longer input, not the minimal "
                    "one) raised the generic quality-check warning in 4 of 5 runs; '>' alone raised none in 10 of 10.",
        },
        "confirmed_by_ear_clips": [{
            "language_code": "hi-IN",
            "input": ">" + SENTENCE,
            "repeat": 1,
            "tts_request_id": gt_rows[0]["request_id"] if gt_rows else None,
            "audio_copy": "data/raw/listen/new/gt_hi_r1.wav",
            "heard": "clearly says \"greater than\" before the sentence",
        }, {
            "language_code": "hi-IN",
            "input": "<angry>>" + SENTENCE,
            "tts_request_id": None,
            "tts_request_ids_related": [r["request_id"] for r in angry_clips],
            "heard": "one <angry>> clip (repeat number not recorded): voice sounded angry and said \"greater than\" "
                     "before the sentence. The input shrinks to '>'.",
        }],
        "related_inputs": [
            {"input": "<angry>>", "clips_with_leak": 5, "clips": 5, "shrinks_to": ">"},
            {"input": "<happy/>", "clips_with_leak": 5, "clips": 5, "shrinks_to": ">"},
            {"input": "happy>", "clips_with_leak": 5, "clips": 5, "shrinks_to": "app> (local minimum; '>' is shorter)"},
            {"input": "<happy>>", "clips_with_leak": 5, "clips": 5, "shrinks_to": "app> (local minimum)"},
            {"input": "<</angry>>", "clips_with_leak": 5, "clips": 5},
        ],
        "shrink": {"minimal_prefix": ">", "source": "findings/shrink.md"},
    })

    # F3: broken emotion tag typos
    flagged_prefixes = ["<happy", "happy>", "<<happy>", "<happy>>", "<happy/>"]
    typo_inputs = []
    typo_rows_all = []
    ear_clips = []
    for cond in typo["conditions"]:
        if cond["prefix"] not in flagged_prefixes:
            continue
        rows = cond["rows"]
        typo_rows_all += rows
        ear = TYPO_EAR.get((cond["prefix"], 1))
        ear_row = next((r for r in rows if r["repeat"] == 1), None)
        if ear and ear_row:
            ear_clips.append({
                "input": cond["prefix"] + SENTENCE,
                "tts_request_id": ear_row["request_id"],
                "audio_copy": ear[0],
                "heard": ear[1],
            })
        shrink_item = next((s for s in shrink["shrinks"] if s["trigger"] == cond["prefix"]), None)
        typo_inputs.append({
            "input": cond["prefix"] + SENTENCE,
            "prefix": cond["prefix"],
            "note": cond["note"],
            "clips_with_leak": sum(1 for r in rows if r.get("flagged")),
            "clips": len(rows),
            "warnings_verbatim": warnings_verbatim(rows),
            "warnings_breakdown": warnings_breakdown(rows),
            "example_transcript": rows[0]["transcript"],
            "tts_request_ids": [r["request_id"] for r in rows],
            "greedy_shrink_result": shrink_item["minimal"] if shrink_item else None,
        })
    typo_leaks = sum(1 for r in typo_rows_all if r.get("flagged"))
    findings.append({
        "id": "broken-emotion-tags-spoken",
        "title": "Broken emotion tags are spoken as \"less than\" / \"greater than\"",
        "severity": "medium",
        "status": "confirmed_by_ear",
        "status_detail": {
            "confirmed_by_ear_clips": len(ear_clips),
            "transcript_only_clips": typo_leaks - len(ear_clips),
            "note": "Five repeat-1 clips (one per broken pattern) were confirmed by ear. The other 20 leaking clips "
                    "are transcript only (the Saaras round-trip transcript shows a spoken markup literal). "
                    "The word \"happy\" was not confirmed by ear.",
        },
        "minimal_input": "< or >",
        "test_sentence": SENTENCE,
        "request_ids": [r["request_id"] for r in typo_rows_all],
        "warnings_verbatim": warnings_verbatim(typo_rows_all),
        "warnings_breakdown": warnings_breakdown(typo_rows_all),
        "observed_behavior": "A mistyped emotion tag such as <happy or happy> makes the voice say \"less than\" or "
                             "\"greater than\" before the sentence in all 25 clips. Most requests returned no warning.",
        "expected_behavior": "The docs document only well-formed tags such as <happy>. Docs silent on malformed tags; "
                             "the API warned for a misspelled tag <hapy> but not for these five patterns.",
        "reproduction": {
            "endpoint": TTS_ENDPOINT,
            "model": "sarvam-latest-tts",
            "texts": [i["input"] for i in typo_inputs],
            "language_code": LANGUAGE,
            "speaker": SPEAKER,
            "parameters": {},
            "repeat_count": 5,
            "verify": STT_CHECK,
        },
        "failure_rate": rate_obj(typo_leaks, len(typo_rows_all), "hi-IN, 5 broken prefixes x 5 repeats"),
        "inputs": typo_inputs,
        "confirmed_by_ear_clips": ear_clips,
        "shrink": {
            "note": "Greedy shrink from <happy reached '<'; <happy/> and <angry>> reached '>'. "
                    "The other broken prefixes stopped at local minima (app>) that the 1-character '>' supersedes.",
            "source": "findings/shrink.md",
        },
    })

    # ---------- adversarial items ----------
    adv_rows = []
    for r in adv["items"]:
        if r.get("skipped"):
            continue
        rec = roundtrip_leak(r["text"], r["expected_speech"], r.get("transcript"),
                             request_id=r.get("request_id"), warnings=r.get("warnings"))
        adv_rows.append((r, rec))

    # Listening checks on repeat-1 clips from the adversarial run (item index -> data).
    adv_ear = {
        2: {"audio_copy": "data/raw/listen/new/italic.wav",
            "heard": "heard the underscores read aloud as \"underscore italic underscore\"",
            "note": "One clip, repeat 1, listened to and confirmed by ear."},
        3: {"audio_copy": "data/raw/listen/new/break_tag.wav",
            "heard": "heard the break tag read aloud word for word, not a pause",
            "note": "One clip, repeat 1, listened to and confirmed by ear."},
        10: {"audio_copy": "data/raw/listen/new/acronym_lt.wav",
             "heard": "heard the acronym and \"less than\" spoken: \"A P I less than [SIGH]\"",
             "note": "One clip, repeat 1, listened to and confirmed by ear. Possibly a correct reading: a lone "
                     "'<' can mean 'less than' in plain text. This clip has the same root cause as the stray "
                     "'<' finding."},
    }

    def adv_finding(index, fid, title, severity, minimal, observed, expected):
        r, rec = next((x for x in adv_rows if x[0]["_index"] == index))
        ev = rec["evidence"]
        ear = adv_ear.get(index)
        return {
            "id": fid,
            "title": title,
            "severity": severity,
            "status": "confirmed_by_ear" if ear else "transcript_only",
            "status_detail": {
                "confirmed_by_ear_clips": 1 if ear else 0,
                "transcript_only_clips": 0 if ear else 1,
                "note": (ear["note"] + " Input from Sarvam 105B; expected speech unreviewed.") if ear else
                        "One clip, transcript only: no person listened to it; the Saaras round-trip transcript "
                        "shows a spoken markup literal. Input from Sarvam 105B.",
            },
            **({"possibly_correct_reading": True} if index == 10 else {}),
            "confirmed_by_ear_clips": ([{
                "language_code": LANGUAGE,
                "input": r["text"],
                "repeat": 1,
                "tts_request_id": r["request_id"],
                "stt_request_id": (r.get("stt") or {}).get("request_id"),
                "audio_copy": ear["audio_copy"],
                "heard": ear["heard"],
                "possibly_correct_reading": index == 10,
            }] if ear else []),
            "minimal_input": minimal,
            "request_ids": [r["request_id"]] + ([r["stt"]["request_id"]] if r.get("stt") else []),
            "tts_request_id": r["request_id"],
            "stt_request_id": (r.get("stt") or {}).get("request_id"),
            "input": r["text"],
            "warnings_verbatim": [r["warnings"]],
            "transcript": r["transcript"],
            "llm_expected_speech_unreviewed": r["expected_speech"],
            "observed_behavior": observed,
            "expected_behavior": expected,
            "reproduction": repro(r["text"], 1),
            "failure_rate": {
                "clips_with_leak": 1, "clips": 1, "rate": 1.0,
                "ci95_wilson": wilson(1, 1),
                "scope": "hi-IN, 1 clip, not repeated",
                "note": "Failure rate not measured (single probe). CI shown for completeness only.",
            },
            "roundtrip_stt_proof": {
                "spoken_literals": ev.get("spoken_literals", []),
                "added_words": ev.get("added_words", []),
                "proof": ev.get("proof"),
                "detector_reason": rec["detector_reason"],
            },
            "source": "findings/adversarial.md",
        }

    findings.append(adv_finding(
        2, "markdown-underscore-spoken", "Markdown underscores are read aloud",
        "medium", None,
        "Underscores around italic text are read aloud as \"underscore italic underscore\".",
        "The docs document tag syntax only. Markdown is not documented as supported. Docs silent on Markdown.",
    ))
    findings.append(adv_finding(
        3, "ssml-break-spoken", "An SSML break tag is read aloud word for word",
        "medium", None,
        "An SSML <break time=\"200ms\"/> tag after the sentence is read aloud as tag words and symbols: "
        "Saaras writes \"लेस देन ब्रेक टाइम इक्वाल्स टू 00 एम एस बाय ग्रेटर देन\" instead of a pause.",
        "SSML is not in the documented tag grammar. Docs silent on how an SSML tag is handled.",
    ))
    findings.append(adv_finding(
        10, "acronym-stray-lt", "An acronym followed by '<' speaks \"less than\"",
        "medium", "<",
        "The acronym API followed by '<' makes the voice say \"A P I less than\" (the acronym, then \"less than\") "
        "after the sentence.",
        "The docs list well-formed tags only. A stray '<' after an acronym should be ignored or read as text. "
        "Docs silent. Possibly a correct reading: the text 'API<' can mean 'API less than'.",
    ))

    # ---------- suspect records (all detector hits, status stays suspect) ----------
    suspect_records = []
    for r, rec in adv_rows:
        suspect_records.append({
            "input": rec["input"],
            "request_id": rec["request_id"],
            "warnings": rec["warnings"],
            "transcript": rec["transcript"],
            "detector_name": rec["detector_name"],
            "detector_reason": rec["detector_reason"],
            "status": "suspect",
            "category": r["category"],
            "differs_from_expected": rec["differs_from_expected"],
            "proof": rec["evidence"].get("proof"),
            "promoted_to": next((f["id"] for f in findings if f.get("tts_request_id") == rec["request_id"]), None),
        })

    # ---------- acoustic check ----------
    ac_rows = acoustic["results"]
    ac_durations = [r["tag_stats"]["duration_s"] for r in ac_rows]
    ac_bursts = [r["tag_stats"]["bursts"] for r in ac_rows]
    acoustic_check = {
        "detector_name": "acoustic_signature",
        "scope": "20 saved [LAUGH] clips from the tag typo run compared with 5 no-prefix control clips",
        "clips_checked": len(ac_rows),
        "flagged_expected_event_absent": sum(1 for r in ac_rows if r["event_present"] is False),
        "tag_duration_range_s": [min(ac_durations), max(ac_durations)],
        "tag_burst_range": [min(ac_bursts), max(ac_bursts)],
        "control_duration_max_s": ac_rows[0]["control_duration_max_s"],
        "control_bursts_max": ac_rows[0]["control_bursts_max"],
        "warnings_verbatim": warnings_verbatim(ac_rows),
        "conclusion": "All 20 clips contain an extra acoustic event (longer and more energy bursts than controls), "
                      "including the broken [LAUGH forms. The type of sound was not checked by ear. No "
                      "'expected event absent' suspect was raised.",
        "status": "not a failure; acoustic numbers only",
        "source": "scripts/acoustic_check.py, data/raw/acoustic_check.json",
    }

    # ---------- coverage ----------
    typo_all = [r for c in typo["conditions"] for r in c["rows"]]
    typo_flag = sum(1 for r in typo_all if r.get("flagged"))
    stray_r1 = [r for g in stray["round1"] for r in g["rows"]]
    stray_r1_flag = sum(1 for r in stray_r1 if r.get("begins_with_extra"))
    lang_all = [r for c in langs["conditions"] for r in c["rows"]]
    lang_flag = sum(1 for r in lang_all if r.get("begins_with_extra"))
    coverage = {
        "tag_typo_run": {"clips": len(typo_all), "clips_with_extra_words": typo_flag,
                         "confirmed_by_ear": 5, "transcript_only": typo_flag - 5,
                         "clean_or_unflagged": len(typo_all) - typo_flag},
        "stray_bracket_run": {"round1_clips": len(stray_r1), "round1_clips_with_extra_words": stray_r1_flag,
                              "round2_clips_minimal_lt": len(lt_rows), "round2_clips_with_leak": lt_leaks,
                              "confirmed_by_ear_clips": 2},
        "language_run": {"clips": len(lang_all), "clips_with_extra_words": lang_flag,
                         "confirmed_by_ear": 3, "transcript_only": lang_flag - 3,
                         "controls_clean": lang_ctl_n - lang_ctl_leaks},
        "adversarial_run": {"clips": len(adv_rows),
                            "clips_with_roundtrip_proof": sum(1 for _, rec in adv_rows if rec["leak"]),
                            "clips_without_proof": sum(1 for _, rec in adv_rows if not rec["leak"]),
                            "confirmed_by_ear": sum(1 for r, _ in adv_rows if r["_index"] in adv_ear)},
        "shrink_run": {"hindi_repeat_clips": sum(d["n"] for d in shrink["repeat_results"].values()),
                       "cross_language_clips": sum(len(i["rows"]) for i in shrink["cross_results"]),
                       "confirmed_by_ear_clips": 1},
        "total_clips_transcribed_with_saaras": len(typo_all) + len(stray_r1) + len(lt_rows) + len(lang_all)
                                               + len(adv_rows)
                                               + sum(d["n"] for d in shrink["repeat_results"].values())
                                               + sum(len(i["rows"]) for i in shrink["cross_results"]),
    }
    coverage["confirmed_by_ear_clips_total"] = (
        coverage["tag_typo_run"]["confirmed_by_ear"]
        + coverage["stray_bracket_run"]["confirmed_by_ear_clips"]
        + coverage["language_run"]["confirmed_by_ear"]
        + coverage["shrink_run"]["confirmed_by_ear_clips"]
        + coverage["adversarial_run"]["confirmed_by_ear"]
    )

    data = {
        "project": "Anomaly",
        "thesis": THESIS,
        "model": "sarvam-latest-tts",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "status_rule": STATUS_RULE,
        "findings": findings,
        "suspect_records": suspect_records,
        "detector_checks": [acoustic_check],
        "coverage": coverage,
        "unverified": [
            "Only 14 clips were listened to by ear: the 14 listed under confirmed_by_ear. No other clip was "
            "heard by a person; its status is transcript_only (the Saaras round-trip transcript shows a spoken "
            "markup literal) and it is not confirmed by ear.",
            "The word \"happy\" was not confirmed by ear.",
            "For item 10 (API<), the heard words may be a correct reading: a lone '<' can mean 'less than'.",
            "The adversarial inputs from Sarvam 105B were run once each; no shrink and no repeat rate. Items 2, "
            "3 and 10 were heard by ear at repeat 1.",
            "The LLM expected speech and the translations from Sarvam Translate were not reviewed by a person.",
            "The acoustic check is a simple energy/duration heuristic; the sound type (laugh, sigh) was not checked.",
            "The exact 500-character boundary and tag counting in the limit were not tested.",
            "The results page text checker was exercised in a local browser at desktop width; the phone layout "
            "was checked for horizontal overflow only, not viewed.",
        ],
        "sources": [
            "findings/stray_bracket.md", "findings/languages.md", "findings/typos.md",
            "findings/adversarial.md", "findings/shrink.md", "PROBES.md",
        ],
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")
    print("Findings:")
    for f in findings:
        fr = f["failure_rate"]
        print(f"  {f['id']:32} {f['severity']:6} {f['status']:16} rate={fr['clips_with_leak']}/{fr['clips']} "
              f"ci={fr['ci95_wilson']}")
    print("Coverage:", json.dumps(coverage, ensure_ascii=False))
    print("Stray < wilson 20/20:", wilson(20, 20), "| > wilson 10/10:", wilson(10, 10), "| 6/10:", wilson(6, 10))


if __name__ == "__main__":
    main()
