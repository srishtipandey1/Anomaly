"""Leak check for staged files and commit messages.

Reads forbidden strings from private/forbidden.txt and fails on any match.
This file never prints the forbidden strings themselves.
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN_FILE = ROOT / "private" / "forbidden.txt"


def load_forbidden():
    if not FORBIDDEN_FILE.exists():
        print("Leak check: private/forbidden.txt is missing.", file=sys.stderr)
        sys.exit(1)
    strings = []
    for line in FORBIDDEN_FILE.read_text(encoding="utf-8").splitlines():
        value = line.strip()
        if value and not value.startswith("#"):
            strings.append(value)
    if not strings:
        print("Leak check: private/forbidden.txt is empty.", file=sys.stderr)
        sys.exit(1)
    return [s.lower() for s in strings]


def find_hits(data, forbidden):
    lowered = data.lower()
    return [index for index, item in enumerate(forbidden) if item in lowered]


def check_staged(forbidden):
    names = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout.split(b"\0")
    failed = False
    for raw_name in names:
        if not raw_name:
            continue
        name = raw_name.decode("utf-8", errors="replace")
        blob = subprocess.run(
            ["git", "show", f":{name}"],
            cwd=ROOT,
            capture_output=True,
        )
        if blob.returncode != 0:
            continue
        if b"\0" in blob.stdout:
            continue
        hits = find_hits(blob.stdout.decode("utf-8", errors="replace"), forbidden)
        for index in hits:
            print(f"Leak check failed: {name} matches forbidden string #{index + 1}.")
            failed = True
    return failed


def check_commit_msg(path, forbidden):
    failed = False
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("#"):
            continue
        lines.append(line)
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        print("Commit message is empty.")
        return True
    if len(lines) > 1:
        print("Commit message must be one line.")
        failed = True
    if "co-authored-by" in "\n".join(lines).lower():
        print("Commit message must not contain Co-authored-by.")
        failed = True
    hits = find_hits("\n".join(lines), forbidden)
    for index in hits:
        print(f"Leak check failed: commit message matches forbidden string #{index + 1}.")
        failed = True
    return failed


def main():
    parser = argparse.ArgumentParser(description="Check for leaked forbidden strings.")
    parser.add_argument("--staged", action="store_true", help="Scan staged files.")
    parser.add_argument("--commit-msg", help="Check this commit message file.")
    args = parser.parse_args()

    forbidden = load_forbidden()
    failed = False
    if args.staged or not args.commit_msg:
        failed = check_staged(forbidden)
    if args.commit_msg:
        failed = check_commit_msg(Path(args.commit_msg), forbidden) or failed
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
