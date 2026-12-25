"""Hostile TTS test input proposer using Sarvam 105B.

Public docs: POST https://api.sarvam.ai/v2/chat/completions, model sarvam-105b.
All suggestions are saved as "unreviewed".
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

API_URL = "https://api.sarvam.ai/v2/chat/completions"
MODEL = "sarvam-105b"
MAX_PROMPT_CHARS = 4000
MAX_INPUT_CHARS = 200
NEEDED = 5
TIMEOUT = 120.0

EMOTION_TAGS = {"happy", "sad", "angry", "fear", "confused", "lust", "whisper", "shout"}
SOUND_TAGS = {"LAUGH", "CRY", "SIGH", "COUGH"}
TAG_RE = re.compile(r"<(/?)([A-Za-z]+)>|\[([A-Za-z0-9]+)\]")

SYSTEM_PROMPT = (
    "You propose hostile test inputs for a text-to-speech model. "
    "Propose 5 different TTS test inputs in Hindi or Hindi-English code-mix. "
    "Each input must be under 200 characters. "
    "Use only these supported tags: emotion tags <happy> <sad> <angry> <fear> "
    "<confused> <lust> <whisper> <shout> (a closing tag like </sad> may end an emotion early), "
    "and sound tags [LAUGH] [CRY] [SIGH] [COUGH]. Do not use any other tag. "
    "Each input needs a short reason that says what failure it may expose. "
    "Do not use placeholder text in any field. "
    "Reply with one JSON object only. The object has the key suggestions holding an array. "
    "Each array item has the keys text (the TTS input), language_code (use hi-IN), "
    "and reason (why it may expose a failure)."
)
DEFAULT_USER_PROMPT = (
    "Propose exactly 5 different hostile TTS test inputs in Hindi or Hindi-English code-mix, "
    "each under 200 characters and each with a reason."
)


def unsupported_tags(text):
    bad = []
    for match in TAG_RE.finditer(text):
        if match.group(2) is not None:
            if match.group(2).lower() not in EMOTION_TAGS:
                bad.append(match.group(0))
        else:
            if match.group(3) not in SOUND_TAGS:
                bad.append(match.group(0))
    return bad


def validate_reply(content, parsed):
    if "..." in content:
        raise ValueError("Reply contains '...' placeholders.")
    raw = []
    if isinstance(parsed, dict):
        for value in parsed.values():
            if isinstance(value, list):
                raw = value
                break
    elif isinstance(parsed, list):
        raw = parsed
    if len(raw) < NEEDED:
        raise ValueError(f"Reply has {len(raw)} items. Need at least {NEEDED}.")
    seen = set()
    for index, item in enumerate(raw, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Item {index} is not an object.")
        text = item.get("text")
        reason = item.get("reason")
        lang = item.get("language_code", "hi-IN")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Item {index} has no text.")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"Item {index} has no reason.")
        if "..." in text or "..." in reason:
            raise ValueError(f"Item {index} contains '...' placeholders.")
        if len(text) >= MAX_INPUT_CHARS:
            raise ValueError(f"Item {index} has {len(text)} characters. Must be under {MAX_INPUT_CHARS}.")
        if lang != "hi-IN":
            raise ValueError(f"Item {index} has language_code {lang!r}. Use hi-IN.")
        bad = unsupported_tags(text)
        if bad:
            raise ValueError(f"Item {index} uses unsupported tags: {', '.join(bad)}.")
        if text in seen:
            raise ValueError(f"Item {index} repeats an earlier input.")
        seen.add(text)
    return raw


def propose_inputs(user_prompt=DEFAULT_USER_PROMPT, repeat=1):
    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is not set.")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    total_chars = sum(len(m["content"]) for m in messages)
    if total_chars > MAX_PROMPT_CHARS:
        raise ValueError(f"Prompt has {total_chars} characters. Limit is {MAX_PROMPT_CHARS}.")

    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
        "response_format": {"type": "json_object"},
    }
    digest = hashlib.sha256(
        json.dumps({"body": body, "repeat": repeat}, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    raw_dir = ROOT / "data" / "raw"
    cache_dir = raw_dir / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = cache_dir / f"llm_{digest}.json"

    cached = False
    if cache_path.exists():
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        response = saved["response"]
        latency_ms = saved["latency_ms"]
        cached = True
    else:
        headers = {
            "api-subscription-key": api_key,
            "content-type": "application/json",
        }
        response = None
        latency_ms = None
        for attempt in range(4):
            started = time.perf_counter()
            result = httpx.post(API_URL, headers=headers, json=body, timeout=TIMEOUT)
            latency_ms = round((time.perf_counter() - started) * 1000, 1)
            if result.status_code == 200:
                response = result.json()
                break
            if result.status_code in (429, 503, 504) and attempt < 3:
                retry_after = result.headers.get("Retry-After")
                try:
                    delay = float(retry_after)
                except (TypeError, ValueError):
                    delay = 2.0 ** attempt
                time.sleep(delay)
                continue
            raise RuntimeError(
                f"LLM request failed with HTTP {result.status_code}: {result.text[:500]}"
            )

    content = ""
    try:
        content = response["choices"][0]["message"].get("content") or ""
    except (KeyError, IndexError, TypeError):
        content = ""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    response_id = response.get("id") or "no-id"
    try:
        parsed = json.loads(content)
    except (json.JSONDecodeError, TypeError) as exc:
        parsed = None
        reason = f"Reply is not valid JSON: {exc}"
    else:
        reason = None
    try:
        if reason:
            raise ValueError(reason)
        raw_suggestions = validate_reply(content, parsed)
    except ValueError as exc:
        rejected_path = raw_dir / f"llm_rejected_{stamp}_{response_id}_r{repeat}.json"
        rejected_path.write_text(
            json.dumps(
                {
                    "timestamp_utc": stamp,
                    "model": MODEL,
                    "response_id": response.get("id"),
                    "latency_ms": latency_ms,
                    "rejection": str(exc),
                    "raw_content": content,
                    "raw_response": response,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        raise ValueError(f"Reply rejected: {exc} Saved raw reply at {rejected_path.name}.")

    cache_path.write_text(
        json.dumps({"response": response, "latency_ms": latency_ms}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    suggestions = []
    for item in raw_suggestions:
        entry = dict(item)
        entry["review_status"] = "unreviewed"
        suggestions.append(entry)

    output = {
        "timestamp_utc": stamp,
        "model": MODEL,
        "prompt_chars": total_chars,
        "repeat": repeat,
        "latency_ms": latency_ms,
        "cached": cached,
        "response_id": response.get("id"),
        "response_fields": sorted(response.keys()),
        "usage": response.get("usage"),
        "finish_reason": (response.get("choices") or [{}])[0].get("finish_reason"),
        "suggestions": suggestions,
        "raw_content": content,
        "raw_response": response,
    }
    out_path = raw_dir / f"llm_{stamp}_{response_id}_r{repeat}.json"
    out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    output["output_path"] = str(out_path)
    return output


def main():
    parser = argparse.ArgumentParser(description="Propose hostile TTS test inputs with Sarvam 105B.")
    parser.add_argument("prompt", nargs="?", default=DEFAULT_USER_PROMPT)
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()

    total_chars = len(SYSTEM_PROMPT) + len(args.prompt)
    est_tokens = round(total_chars / 3.5)
    print("--- System prompt ---")
    print(SYSTEM_PROMPT)
    print("--- User prompt ---")
    print(args.prompt)
    print(f"Characters: {total_chars} / {MAX_PROMPT_CHARS} (system + user)")
    print(f"Estimated usage: 1 chat request, model {MODEL}, about {est_tokens} input tokens, output up to 5 suggestions")
    if total_chars > MAX_PROMPT_CHARS:
        print("Over the character limit.")
        return 1
    answer = input("Proceed and send this request? Type yes: ").strip().lower()
    if answer != "yes":
        print("Cancelled. No request sent.")
        return 0
    try:
        result = propose_inputs(args.prompt, args.repeat)
    except Exception as exc:
        print(f"Error: {exc}")
        return 1
    print(f"Output: {result['output_path']}")
    print(f"Latency ms: {result['latency_ms']}")
    print(f"Response ID: {result['response_id']}")
    print(f"Usage: {result['usage']}")
    print(f"Response fields: {result['response_fields']}")
    print(f"Raw reply: {result['raw_content']}")
    print(f"Suggestions ({len(result['suggestions'])}), all marked unreviewed:")
    for index, item in enumerate(result["suggestions"], 1):
        text = str(item.get("text", "")).replace("\n", "\\n")
        print(f"{index}. [{item.get('review_status')}] ({item.get('language_code', '?')}, {len(str(item.get('text', '')))} chars) {text} | reason: {item.get('reason', '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
