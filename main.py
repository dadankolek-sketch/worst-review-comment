#!/usr/bin/env python3
"""Write the one-line pull-request review comment to entry.txt."""

import os
import sys
from pathlib import Path

COMMENT = (
    "LGTM. Approved so it stops being in my queue. "
    "If it breaks, the diff is in the history."
)

MAX_LEN = 160
REPO_DIR = Path(__file__).resolve().parent


def output_dir() -> Path:
    """Directory for entry.txt: MAKEFUN_OUTPUT_DIR, else /output, else repo/output."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR")
    target = Path(raw) if raw else Path("/output")
    try:
        target.mkdir(parents=True, exist_ok=True)
    except OSError:
        target = REPO_DIR / "output"
        target.mkdir(parents=True, exist_ok=True)
    return target


def main() -> int:
    length = len(COMMENT)
    if length == 0 or length > MAX_LEN:
        print(
            f"comment length {length} out of range 1..{MAX_LEN}",
            file=sys.stderr,
        )
        return 1

    entry = output_dir() / "entry.txt"
    entry.write_text(COMMENT + "\n", encoding="utf-8")

    print(length)
    print(COMMENT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
