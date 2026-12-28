"""Play four cached Hindi number clips from Sarvam's latest TTS model.

All four clips are repeat 1, confirmed by ear, and saved locally. No API
calls are made. Steps 1 and 3 show the written range that goes wrong;
steps 2 and 4 show the fixed or control text.

Run with: python -m src.demo_numbers
"""

import argparse
import sys
import time
from pathlib import Path

try:
    import winsound
except ImportError:
    winsound = None

ROOT = Path(__file__).resolve().parent.parent
MODEL_LABEL = "Sarvam's latest TTS model"
PAUSE_SECONDS = 2

STEPS = [
    {
        "title": "₹500-1000 (goes wrong)",
        "input": "कीमत ₹500-1000 है।",
        "clip": ROOT / "data" / "raw" / "listen" / "ranges" / "latest_range_rupee_500_1000_r1.wav",
    },
    {
        "title": "500 से 1000 रुपये (fixed)",
        "input": "कीमत 500 से 1000 रुपये है।",
        "clip": ROOT / "data" / "raw" / "listen" / "fixes" / "latest_fix_500_se_1000_rupees_r1.wav",
    },
    {
        "title": "5-10 (goes wrong)",
        "input": "खुराक 5-10 गोलियां हैं।",
        "clip": ROOT / "data" / "raw" / "listen" / "ranges" / "latest_range_5_10_r1.wav",
    },
    {
        "title": "5 से 10 (fixed, control)",
        "input": "खुराक 5 से 10 गोलियां हैं।",
        "clip": ROOT / "data" / "raw" / "listen" / "ranges" / "latest_control_5_se_10_r1.wav",
    },
]


def play_audio(path):
    if winsound is None:
        print("Audio playback is only available on Windows.")
        return False
    try:
        winsound.PlaySound(str(path), winsound.SND_FILENAME)
    except RuntimeError as exc:
        print(f"Playback failed: {exc}")
        return False
    return True


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Play four cached number clips.")
    parser.add_argument("--no-play", action="store_true", help="Print the steps only.")
    args = parser.parse_args()

    missing = [step for step in STEPS if not step["clip"].is_file()]
    if missing:
        print("A cached clip is missing. Nothing played.")
        return 1

    print(f"Model: {MODEL_LABEL}")
    print("Cached clips, repeat 1, confirmed by ear. No API calls.")
    for index, step in enumerate(STEPS, start=1):
        print(f"\n{index}. {step['title']}")
        print(f"   Input: {step['input']}")
        if not args.no_play:
            play_audio(step["clip"])
            if index < len(STEPS):
                time.sleep(PAUSE_SECONDS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
