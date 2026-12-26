"""Orthogonal detectors for tag leaks.

Two checks that do not depend on the same signal:

1. roundtrip_leak: the API's own Saaras STT transcribes the tag's literal
   characters as spoken words inside the expected sentence. This is
   transcript-only evidence, not confirmed by ear.
2. acoustic_signature: lightweight WAV energy check for sound tags
   ([LAUGH], [SIGH]). If the tag is silently skipped the transcript may look
   clean, so this flags "expected acoustic event absent" as a separate suspect.

Every detector returns a suspect record with the keys
{input, request_id, warnings, transcript, detector_name, detector_reason, status}.
A detector always sets status to "suspect". Packaging upgrades it only with an
explicit listening check (confirmed_by_ear) or a roundtrip transcript result
(transcript_only). A transcript result is not confirmed by ear.
Nothing is silently promoted.
"""

import json
import math
import re
import sys
import wave
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Transcript spelling variants that count as the same expected word.
VARIANTS = {"ये": "यह", "बिलकुल": "बिल्कुल"}

MARKUP_FRAGMENT = re.compile(
    r"<[^>]*>?|\[[^\]]*\]?|[A-Za-z]+[>\]]|\*\*[^*]+\*\*|_[^_]+_|₹[0-9,]+"
)
TRIM_CHARS = re.compile(r"[।,.?!;:\"'()\[\]<>/\\*_=₹|–—]")

# Spoken names of literal markup characters, in the scripts Saaras writes.
# A round-trip proof needs one of these in the transcript while the character
# is present in the input and absent from the expected speech.
SPOKEN_LITERALS = {
    "<": ["लेस", "less", "লেস", "லெஸ்", "లెస్", "લેસ", "ಲೆಸ್", "ലെസ്", "ਲੈਸ", "ଲେସ"],
    ">": ["ग्रेटर", "greater", "গ্রেটার", "கிரேட்டர்", "గ్రేటర్", "ગ્રેટર", "ಗ್ರೇಟರ್", "ഗ്രേറ്റർ",
          "ਗ੍ਰੇਟਰ", "ଗ୍ରେଟର"],
    "_": ["अंडरस्कोर", "underscore"],
    "*": ["एस्टरिस्क", "एस्टरिक", "स्टार", "asterisk", "star"],
    "/": ["स्लैश", "slash"],
    "=": ["इक्वाल्स", "इक्वल्स", "equals", "बराबर"],
    '"': ["क्वोट", "quote"],
    "#": ["हैश", "hash"],
    "|": ["पाइप", "pipe"],
    "{": ["ब्रेस", "brace"],
    "}": ["ब्रेस", "brace"],
}


def normalize_tokens(text):
    text = TRIM_CHARS.sub(" ", text or "")
    return [VARIANTS.get(tok.lower(), tok.lower()) for tok in text.split() if tok]


def word_diff(expected, transcript):
    """Match expected words in order; every other transcript word is added."""
    exp = normalize_tokens(expected)
    got = normalize_tokens(transcript)
    used = [False] * len(got)
    j = 0
    for i, tok in enumerate(got):
        if j < len(exp) and tok == exp[j]:
            used[i] = True
            j += 1
    added = [{"word": tok, "position": i + 1} for i, tok in enumerate(got) if not used[i]]
    return {
        "expected_tokens": exp,
        "tokens": got,
        "added": added,
        "added_words": [a["word"] for a in added],
        "missing": exp[j:],
    }


def markup_fragments(text, expected):
    """Syntax fragments in the input that are not words of the expected speech."""
    expected_tokens = set(normalize_tokens(expected))
    fragments = []
    for frag in MARKUP_FRAGMENT.findall(text or ""):
        if frag.lower() in expected_tokens:
            continue
        if frag not in fragments:
            fragments.append(frag)
    return fragments


def spoken_literals(input_text, expected_speech, transcript):
    """Markup characters whose spoken name appears in the transcript."""
    exp_text = (expected_speech or "").lower()
    exp_tokens = set(normalize_tokens(expected_speech))
    got_tokens = normalize_tokens(transcript)
    hits = []
    for char, markers in SPOKEN_LITERALS.items():
        if char not in (input_text or ""):
            continue
        for marker in markers:
            if marker in exp_text or marker in exp_tokens:
                continue
            for tok in got_tokens:
                if tok == marker or (len(marker) >= 4 and marker in tok):
                    hits.append({"char": char, "marker": marker, "token": tok})
                    break
    return hits


def suspect_record(input_text, request_id, warnings, transcript, detector_name,
                   detector_reason, *, leak=False, differs=False, evidence=None):
    record = {
        "input": input_text,
        "request_id": request_id,
        "warnings": warnings,
        "transcript": transcript,
        "detector_name": detector_name,
        "detector_reason": detector_reason,
        "status": "suspect",
    }
    record["leak"] = leak
    record["differs_from_expected"] = differs
    record["evidence"] = evidence or {}
    return record


def roundtrip_leak(input_text, expected_speech, transcript, request_id=None, warnings=None):
    """Default tag-leak evidence: STT heard a markup literal as speech."""
    if transcript is None:
        return suspect_record(
            input_text, request_id, warnings, None, "roundtrip_leak",
            "No transcript; nothing to compare.",
        )
    diff = word_diff(expected_speech, transcript)
    frags = markup_fragments(input_text, expected_speech)
    hits = spoken_literals(input_text, expected_speech, transcript)
    evidence = {
        "expected_speech": expected_speech,
        "added_words": diff["added_words"],
        "missing_words": diff["missing"],
        "markup_fragments": frags,
        "spoken_literals": hits,
    }
    if hits:
        spoken = ", ".join(f"'{h['char']}' heard as '{h['token']}'" for h in hits)
        reason = (
            f"Saaras heard the markup literal {spoken} as speech. "
            f"Input markup: {', '.join(frags) or '(markup)'}. "
            "The API's own STT transcribes literal markup syntax as words inside the sentence."
        )
        evidence["proof"] = "roundtrip_stt"
        return suspect_record(input_text, request_id, warnings, transcript, "roundtrip_leak",
                              reason, leak=True, differs=True, evidence=evidence)
    if diff["added_words"] or diff["missing"]:
        reason = (
            "Transcript differs from the expected speech, but no markup literal was heard as speech: "
            f"added={diff['added_words']}, missing={diff['missing']}. "
            "Words may be the same content written in another script or as digits."
        )
        evidence["proof"] = None
        return suspect_record(input_text, request_id, warnings, transcript, "transcript_diff",
                              reason, leak=False, differs=True, evidence=evidence)
    evidence["proof"] = None
    return suspect_record(
        input_text, request_id, warnings, transcript, "roundtrip_leak",
        "Transcript matches the expected speech; no markup literal was heard.", evidence=evidence,
    )


def _rms_frames(mono, win, hop):
    out = []
    limit = max(1, len(mono) - win + 1)
    for start in range(0, limit, hop):
        chunk = mono[start:start + win]
        if not chunk:
            break
        acc = 0.0
        for value in chunk:
            acc += value * value
        out.append(math.sqrt(acc / len(chunk)))
    return out


def wav_stats(path):
    """Lightweight acoustic numbers for one 16-bit PCM WAV clip."""
    path = Path(path)
    with wave.open(str(path), "rb") as wav:
        channels = wav.getnchannels()
        width = wav.getsampwidth()
        rate = wav.getframerate()
        frames = wav.getnframes()
        raw = wav.readframes(frames)
    if width != 2:
        return {"error": f"sample width {width} is not 16-bit"}
    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()
    mono = samples[0::channels] if channels > 1 else samples
    if not mono or rate <= 0:
        return {"error": "empty audio"}
    duration = len(mono) / rate
    win = max(1, int(rate * 0.02))
    hop = max(1, int(rate * 0.01))
    rms = _rms_frames(mono, win, hop)
    if not rms:
        return {"error": "no frames"}
    peak = max(rms)
    if peak <= 0:
        peak = 1.0
    active = [value > 0.08 * peak for value in rms]
    bursts = 0
    in_run = False
    gap = 0
    for flag in active:
        if flag:
            if not in_run:
                bursts += 1
                in_run = True
            gap = 0
        else:
            gap += 1
            if gap >= 5:
                in_run = False
    return {
        "duration_s": round(duration, 3),
        "peak_rms": round(peak, 1),
        "mean_rms": round(sum(rms) / len(rms), 1),
        "active_ratio": round(sum(active) / len(active), 3),
        "bursts": bursts,
        "normalized_peak": round(peak / 32768.0, 4),
    }


def expected_event_absent(tag_audio, control_audios, tag_input=None, request_id=None,
                          warnings=None, margin_s=0.25):
    """Flag 'expected acoustic event absent' when a sound-tag clip adds no audio."""
    tag_stats = wav_stats(tag_audio)
    control_stats = [wav_stats(p) for p in control_audios]
    control_stats = [s for s in control_stats if "error" not in s]
    if "error" in tag_stats or not control_stats:
        return {
            "detector_name": "acoustic_signature",
            "detector_reason": "Audio could not be analyzed.",
            "status": "suspect",
            "event_present": None,
            "evidence": {"tag": tag_stats, "controls": control_stats},
        }
    max_control_duration = max(s["duration_s"] for s in control_stats)
    max_control_bursts = max(s["bursts"] for s in control_stats)
    longer = tag_stats["duration_s"] > max_control_duration + margin_s
    more_bursts = tag_stats["bursts"] > max_control_bursts
    present = longer or more_bursts
    if present:
        reason = (
            f"Clip is {tag_stats['duration_s']} s with {tag_stats['bursts']} energy burst(s); "
            f"controls reach {max_control_duration} s and {max_control_bursts} burst(s). "
            "An extra acoustic event is present, but its type was not checked by ear."
        )
    else:
        reason = (
            f"Clip is {tag_stats['duration_s']} s with {tag_stats['bursts']} energy burst(s); "
            f"controls reach {max_control_duration} s and {max_control_bursts} burst(s). "
            "The expected acoustic event appears to be absent. Suspect only."
        )
    return {
        "input": tag_input,
        "request_id": request_id,
        "warnings": warnings,
        "transcript": None,
        "detector_name": "acoustic_signature",
        "detector_reason": reason,
        "status": "suspect",
        "event_present": present,
        "evidence": {"tag": tag_stats, "controls": control_stats},
    }


def wilson(k, n, z=1.959963984540054):
    """95% Wilson score interval for k successes in n trials."""
    if n <= 0:
        return None
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]
