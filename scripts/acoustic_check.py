"""Lightweight acoustic check for sound tags on saved clips (no API calls).

Reads the [LAUGH] clips and the no-prefix control clips from the tag typo run
(data/raw/typo_hunt_run_20261226T045802Z.json), compares simple WAV energy
numbers, and writes a suspect check for "expected acoustic event absent".
Output: data/raw/acoustic_check.json plus a printed table.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.detectors import expected_event_absent, wav_stats  # noqa: E402

RUN = ROOT / "data" / "raw" / "typo_hunt_run_20261226T045802Z.json"
OUT = ROOT / "data" / "raw" / "acoustic_check.json"


def main():
    run = json.loads(RUN.read_text(encoding="utf-8"))
    controls = []
    for cond in run["conditions"]:
        if cond["prefix"] == "":
            controls = cond["rows"]
    control_paths = [ROOT / "data" / "raw" / r["audio_file"] for r in controls]
    results = []
    for cond in run["conditions"]:
        if cond["label"] not in ("sound_control_laugh", "sound_open_laugh", "sound_close_laugh",
                                 "sound_double_laugh"):
            continue
        for row in cond["rows"]:
            audio = ROOT / "data" / "raw" / row["audio_file"]
            record = expected_event_absent(
                audio, control_paths, tag_input=f"{cond['prefix']}...",
                request_id=row["request_id"], warnings=row["warnings"],
            )
            entry = {
                "control_group": cond["prefix"],
                "label": cond["label"],
                "repeat": row["repeat"],
                "request_id": row["request_id"],
                "warnings": row["warnings"],
                "transcript": row.get("transcript"),
                "flagged_added_words": row.get("flagged"),
                "event_present": record.get("event_present"),
                "detector_name": record["detector_name"],
                "detector_reason": record["detector_reason"],
                "status": "suspect",
                "tag_stats": record["evidence"]["tag"],
                "control_duration_max_s": max(
                    s["duration_s"] for s in record["evidence"]["controls"]
                ),
                "control_bursts_max": max(s["bursts"] for s in record["evidence"]["controls"]),
            }
            results.append(entry)
            stats = entry["tag_stats"]
            print(
                f"{cond['prefix']:8} r{row['repeat']}: dur={stats['duration_s']}s "
                f"bursts={stats['bursts']} active={stats['active_ratio']} "
                f"vs control dur<={entry['control_duration_max_s']}s "
                f"bursts<={entry['control_bursts_max']} -> event_present={entry['event_present']} "
                f"warnings={row['warnings']} transcript={row.get('transcript')}"
            )
    control_stats = [wav_stats(p) for p in control_paths]
    OUT.write_text(json.dumps({"source_run": RUN.name, "controls": control_stats, "results": results},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    absent = sum(1 for r in results if r["event_present"] is False)
    print(f"\nSound-tag clips flagged 'expected acoustic event absent': {absent} of {len(results)} (suspect)")
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
