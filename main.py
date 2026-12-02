#!/usr/bin/env python3
"""Drama Queen Houseplant — make.fun entry.

The entry is a single line spoken by a houseplant that nobody has
watered: one complaint, delivered with maximum drama. This script is
only the courier. It copies that fixed line, word for word, into
``<output>/entry.txt`` so the bounty judge can read it. It does not
invent text, choose between drafts, or alter the line in any way —
the line below is the entry, exactly as written.

Usage::

    python3 main.py [--output <dir>] [--check]

``--output`` defaults to ``$MAKEFUN_OUTPUT_DIR`` and then ``/output``.
``--check`` only validates the line against the bounty gate (one line,
one sentence, 1-160 characters, at most 25 words) and writes nothing.
The file is written with no trailing newline, so it holds exactly
the one line.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# The entry, word for word. A houseplant, three weeks unwatered,
# filing its complaint with the drama it deserves.
ENTRY_LINE = (
    "I haven't been watered in three weeks, so now I'm "
    "photosynthesizing pure resentment and rehearsing my "
    "eulogy in a British accent."
)

# The gate the line must clear: one line, one sentence, short enough
# to be a single breath of complaint.
CHAR_LIMIT = 160
WORD_LIMIT = 25
SENTENCE_ENDINGS = ".!?"


def measure(line: str) -> tuple[int, int]:
    """Return the (character count, word count) of a candidate line."""
    return len(line), len(line.split())


def violations(line: str) -> list[str]:
    """Collect every way `line` breaks the gate, if any."""
    faults: list[str] = []
    chars, words = measure(line)
    if not 1 <= chars <= CHAR_LIMIT:
        faults.append(f"line is {chars} characters, gate allows 1-{CHAR_LIMIT}")
    if "\n" in line or "\r" in line:
        faults.append("line must be a single line")
    if not line.strip():
        faults.append("line must not be empty")
    if line != line.strip():
        faults.append("line must not start or end with whitespace")
    if words > WORD_LIMIT:
        faults.append(f"line is {words} words, gate allows at most {WORD_LIMIT}")
    if "  " in line:
        faults.append("line must not contain double spaces")
    endings = sum(line.count(mark) for mark in SENTENCE_ENDINGS)
    if endings != 1 or line[-1] not in SENTENCE_ENDINGS:
        faults.append("line must be exactly one sentence")
    return faults


def emit(line: str, out_dir: str | os.PathLike[str]) -> Path:
    """Write `line` to entry.txt inside `out_dir`, no trailing newline."""
    target = Path(out_dir) / "entry.txt"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(line, encoding="utf-8")
    return target


def run(argv: list[str] | None = None) -> int:
    """Parse arguments, validate the line, and write or check it."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Write the drama queen houseplant's one line to entry.txt."
    )
    parser.add_argument(
        "--output",
        default=os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
        help="directory to write entry.txt into "
        "(default: $MAKEFUN_OUTPUT_DIR or /output)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the line and exit without writing anything",
    )
    args = parser.parse_args(argv)

    faults = violations(ENTRY_LINE)
    if faults:
        print("invalid entry: " + "; ".join(faults), file=sys.stderr)
        return 1

    if args.check:
        chars, words = measure(ENTRY_LINE)
        print(f"entry OK: {chars} characters, {words} words, one line, one sentence")
        return 0

    target = emit(ENTRY_LINE, args.output)
    chars, words = measure(ENTRY_LINE)
    print(f"wrote {target} ({chars} characters, {words} words)")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
