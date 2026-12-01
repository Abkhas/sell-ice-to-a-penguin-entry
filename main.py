#!/usr/bin/env python3
"""Sell Ice to a Penguin in One Line -- make.fun entry.

Writes a single line of text (at most 199 characters) that sells ice
to a penguin, to ``<output-dir>/entry.txt``. The output directory is
taken from the ``MAKEFUN_OUTPUT_DIR`` environment variable when the
grader sets it, falls back to ``/output`` when that directory exists
and is writable, and otherwise uses a local ``out`` directory beside
this file.

The line: a pedigree pitch with a sharp turn. The penguin does not
need more ice -- it needs ice with a history worth buying: hand-chipped
from the very berg its grandfather proposed on, and guaranteed to
outlast his marriage.

Why this sells: a penguin already owns all the ice it could want, so
arguing quantity is a lost cause. The pitch works by moving the sale
from the commodity to its story -- a berg with a family history, a
proposal, a marriage that did not last -- and letting the penguin buy
the one thing it cannot chip off its own floe: a past.

Standard library only. Exit code 0 on success.
"""

import os
import sys
import tempfile

LINE = (
    "You do not need more ice, you need ice with a pedigree: "
    "hand-chipped from the berg your grandfather proposed on, and "
    "guaranteed to outlast his marriage."
)


def resolve_output_dir():
    """Pick the directory that will receive entry.txt."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir and os.path.isdir(env_dir) and os.access(env_dir, os.W_OK):
        return env_dir
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output"
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "out")


def main():
    text = LINE
    if not (1 <= len(text) <= 199):
        print("line must be 1-199 characters, got %d" % len(text),
              file=sys.stderr)
        return 1
    if text != text.strip() or "\n" in text:
        print("line must be a single non-blank line", file=sys.stderr)
        return 1
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Atomic write: readers never see a half-written line.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix="entry-",
                                    suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        # mkstemp makes a 0600 file; the grader reads entry.txt as a
        # different user, so it must be world-readable before the rename.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    print("wrote %d characters to %s" % (len(text), path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
