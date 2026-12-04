#!/usr/bin/env python3
"""Write the one-line pull-request review comment to entry.txt.

Output contract
---------------
The judge reads exactly one file: ``entry.txt``, holding one line of UTF-8
text between 1 and ``MAX_CHARS`` (160) characters, and nothing else on that
line. An empty comment or one over the cap is refused with exit status 1 and
no file is written, so the judge never sees an invalid entry.

Where that file goes:

* ``$MAKEFUN_OUTPUT_DIR/entry.txt`` when the environment variable is set;
* ``/output/entry.txt`` when it is not (the harness mounts the deliverable
  there);
* ``<repo>/output/entry.txt`` as a last resort when the directory above
  cannot be created, e.g. outside a sandbox where ``/output`` is read-only.

The chosen directory is created with parents as needed. Comment syntax
(``<!-- -->``, ``//``, ``#``) is stripped before the length is measured and
before the text is written, so a comment pasted with its markers still
produces a clean one-line file.
"""

import os
import re
import sys
from pathlib import Path

COMMENT = (
    "LGTM. Approved so it stops being in my queue. "
    "If it breaks, the diff is in the history."
)

MAX_CHARS = 160
REPO_DIR = Path(__file__).resolve().parent

HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
LINE_PREFIXES = ("//", "/*", "*/", "#")
TRAILING_COMMENT = re.compile(r"\s+//.*$")


def strip_comments(text: str) -> str:
    """Return text as one clean line with comment markers removed.

    ``<!-- ... -->`` blocks are dropped, leading ``//``, ``/*``, ``*/`` and
    ``#`` markers are stripped, trailing ``// ...`` comments are cut off, and
    the surviving lines are joined with single spaces.
    """
    text = HTML_COMMENT.sub(" ", text)
    text = text.replace("/*", " ").replace("*/", " ")
    lines = []
    for line in text.splitlines():
        line = line.strip()
        for prefix in LINE_PREFIXES:
            if line.startswith(prefix):
                line = line[len(prefix):].strip()
                break
        line = TRAILING_COMMENT.sub("", line).strip()
        if line:
            lines.append(line)
    return " ".join(" ".join(lines).split())


def output_dir() -> Path:
    """Return the directory entry.txt belongs in, creating it if needed.

    ``$MAKEFUN_OUTPUT_DIR`` wins when set, otherwise ``/output`` is used. When
    that directory cannot be created (no permission, no sandbox), the
    repo-local ``output/`` directory is used instead.
    """
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR")
    target = Path(raw) if raw else Path("/output")
    try:
        target.mkdir(parents=True, exist_ok=True)
    except OSError:
        target = REPO_DIR / "output"
        target.mkdir(parents=True, exist_ok=True)
    return target


def main() -> int:
    comment = strip_comments(COMMENT)
    length = len(comment)
    if length == 0 or length > MAX_CHARS:
        print(
            f"comment length {length} out of range 1..{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1

    entry = output_dir() / "entry.txt"
    entry.write_text(comment + "\n", encoding="utf-8")

    print(length)
    print(comment)
    return 0


if __name__ == "__main__":
    sys.exit(main())
