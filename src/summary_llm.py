"""Turn the raw TTS warnings into plain-language summaries with Sarvam 105B.

One chat call, cached. The output is saved as unreviewed; a person reads it
before it goes into any public file.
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
TIMEOUT = 120.0
MAX_PROMPT_CHARS = 3000

WARNINGS = [
    "Some of the audio could not be quality-checked, so it may contain mistakes.",
    "'hapy' tag was resolved to '<happy>'",
    "'excited' tag was resolved to '<happy>'",
    "conflicting tags '<happy> <sad>' resolved to '<sad>'",
]

SYSTEM_PROMPT = (
    "You explain TTS API warnings to a non-engineer in plain English. "
    "The user gives 4 numbered warnings. Return exactly 4 items, in the same order, one for each warning. "
    "For each warning: means is one short sentence on what a listener may hear, based only on the warning text. "
    "does_not_say is one short sentence on which detail the warning leaves out (for example, which part of the "
    "audio failed, or which words were spoken). Do not write it as a guarantee. "
    "Do not add facts that are not in the warning text. "
    'Reply with one JSON object only: {"warnings": [{"warning": ..., "means": ..., "does_not_say": ...}]}. '
    "No placeholder text."
)
USER_PROMPT = (
    "Warnings observed verbatim from a text-to-speech API, one per item:\n"
    + "\n".join(f"{i}. {w}" for i, w in enumerate(WARNINGS, 1))
    + "\nReturn exactly 4 items, same order. Some requests that spoke tag markup aloud returned warnings null."
)


def main():
    parser = argparse.ArgumentParser(description="Summarize raw warnings with Sarvam 105B.")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()

    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is not set.")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_PROMPT},
    ]
    total_chars = sum(len(m["content"]) for m in messages)
    print(f"Plan: 1 chat call ({MODEL}), prompt {total_chars} / {MAX_PROMPT_CHARS} chars, 4 warnings.")
    if total_chars > MAX_PROMPT_CHARS:
        raise RuntimeError("Prompt is over the character limit.")
    if args.plan:
        return 0
    if not args.yes:
        answer = input("Proceed and send this request? Type yes: ").strip().lower()
        if answer != "yes":
            print("Cancelled. No request sent.")
            return 0

    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
    }
    digest = hashlib.sha256(
        json.dumps({"kind": "llm_summary", "body": body, "repeat": 2}, sort_keys=True,
                   ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    raw_dir = ROOT / "data" / "raw"
    cache_dir = raw_dir / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = cache_dir / f"sum_{digest}.json"
    cached = False
    if cache_path.exists():
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        response = saved["response"]
        latency_ms = saved["latency_ms"]
        cached = True
    else:
        headers = {"api-subscription-key": api_key, "content-type": "application/json"}
        result = None
        for attempt in range(4):
            started = time.perf_counter()
            res = httpx.post(API_URL, headers=headers, json=body, timeout=TIMEOUT)
            latency_ms = round((time.perf_counter() - started) * 1000, 1)
            if res.status_code == 200:
                result = res
                break
            if res.status_code in (429, 503, 504) and attempt < 3:
                try:
                    delay = float(res.headers.get("Retry-After"))
                except (TypeError, ValueError):
                    delay = 2.0 ** attempt
                time.sleep(delay)
                continue
            raise RuntimeError(f"105B request failed with HTTP {res.status_code}: {res.text[:500]}")
        response = result.json()
        cache_path.write_text(json.dumps({"response": response, "latency_ms": latency_ms},
                                         ensure_ascii=False, indent=2), encoding="utf-8")
    content = response["choices"][0]["message"].get("content") or ""
    if "..." in content:
        raise ValueError("Reply contains '...' placeholders.")
    parsed = json.loads(content)
    items = parsed.get("warnings") if isinstance(parsed, dict) else None
    if not isinstance(items, list) or len(items) != len(WARNINGS):
        raise ValueError(f"Reply has {len(items) if isinstance(items, list) else 0} warnings; need {len(WARNINGS)}.")
    items = items[:len(WARNINGS)]
    for i, item in enumerate(items, 1):
        # 105B wrote one key as "does_does_not_say" in this run; accept it as a key typo.
        if "does_not_say" not in item and isinstance(item.get("does_does_not_say"), str):
            item["does_not_say"] = item.pop("does_does_not_say")
        for key in ("warning", "means", "does_not_say"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"Item {i} has no {key}.")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = {
        "timestamp_utc": stamp,
        "model": MODEL,
        "prompt_chars": total_chars,
        "latency_ms": latency_ms,
        "cached": cached,
        "response_id": response.get("id"),
        "review_status": "unreviewed",
        "warnings": items,
    }
    out_path = raw_dir / f"llm_summary_{stamp}.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Response id: {response.get('id')}, cached={cached}, latency_ms={latency_ms}")
    for item in items:
        print(f"- warning: {item['warning']}")
        print(f"  means: {item['means']}")
        print(f"  does not say: {item['does_not_say']}")
    print(f"Saved {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
