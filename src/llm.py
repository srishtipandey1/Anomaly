"""Hostile TTS test input proposer using Sarvam 105B.

Public docs: POST https://api.sarvam.ai/v2/chat/completions, model sarvam-105b.
"""

import argparse
import hashlib
import json
import os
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
TIMEOUT = 120.0

SYSTEM_PROMPT = (
    "You propose hostile test inputs for a text-to-speech model. "
    "Probe emotion tags, sound tags, mixed scripts, punctuation, repeated characters, "
    "and boundary lengths up to 500 characters. Keep each input safe and short. "
    "Reply with one JSON object only: "
    '{"suggestions":[{"text":"...","language_code":"hi-IN","reason":"..."}]}'
)
DEFAULT_USER_PROMPT = "Propose 5 hostile TTS test inputs for Hindi (hi-IN)."


def propose_inputs(user_prompt=DEFAULT_USER_PROMPT, repeat=1, count=5):
    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is not set.")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"{user_prompt} Return exactly {count} suggestions."},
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
        cache_path.write_text(
            json.dumps({"response": response, "latency_ms": latency_ms}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    content = ""
    try:
        content = response["choices"][0]["message"].get("content") or ""
    except (KeyError, IndexError, TypeError):
        content = ""
    parsed = None
    parse_error = None
    try:
        parsed = json.loads(content)
    except (json.JSONDecodeError, TypeError) as exc:
        parse_error = str(exc)

    raw_suggestions = []
    if isinstance(parsed, dict):
        for value in parsed.values():
            if isinstance(value, list):
                raw_suggestions = value
                break
    elif isinstance(parsed, list):
        raw_suggestions = parsed
    suggestions = []
    for item in raw_suggestions:
        if isinstance(item, dict):
            entry = dict(item)
        else:
            entry = {"text": str(item)}
        entry["review_status"] = "unreviewed"
        suggestions.append(entry)
    if not suggestions:
        suggestions = [
            {
                "text": content,
                "review_status": "unreviewed",
                "parse_error": parse_error or "no suggestions list in reply",
            }
        ]

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    response_id = response.get("id") or "no-id"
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
        "parse_error": parse_error,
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
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()

    user_prompt = f"{args.prompt} Return exactly {args.count} suggestions."
    total_chars = len(SYSTEM_PROMPT) + len(user_prompt)
    est_tokens = round(total_chars / 3.5)
    print(f"Prompt: {user_prompt}")
    print(f"Characters: {total_chars} / {MAX_PROMPT_CHARS} (system + user)")
    print(f"Estimated usage: 1 chat request, model {MODEL}, about {est_tokens} input tokens, output up to {args.count} suggestions")
    if total_chars > MAX_PROMPT_CHARS:
        print("Over the character limit.")
        return 1
    answer = input("Proceed and send this request? Type yes: ").strip().lower()
    if answer != "yes":
        print("Cancelled. No request sent.")
        return 0
    try:
        result = propose_inputs(args.prompt, args.repeat, args.count)
    except Exception as exc:
        print(f"Error: {exc}")
        return 1
    print(f"Output: {result['output_path']}")
    print(f"Latency ms: {result['latency_ms']}")
    print(f"Response ID: {result['response_id']}")
    print(f"Usage: {result['usage']}")
    print(f"Response fields: {result['response_fields']}")
    print(f"Suggestions ({len(result['suggestions'])}), all marked unreviewed:")
    for index, item in enumerate(result["suggestions"], 1):
        text = str(item.get("text", "")).replace("\n", "\\n")
        print(f"{index}. [{item.get('review_status')}] ({item.get('language_code', '?')}) {text} | reason: {item.get('reason', '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
