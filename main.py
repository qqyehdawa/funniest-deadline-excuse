#!/usr/bin/env python3
"""make.fun entry program: outputs the one-line deadline excuse.

The entry is the line itself (at most 120 characters). This program reads
it from excuse.txt, checks the length, writes it to /output/entry.txt and
prints it to stdout. Deterministic: no network, no randomness, no
timestamps; running it twice produces identical output.
"""
import hashlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "excuse.txt"
MAX_CHARS = 120


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def main():
    if not SRC.is_file():
        return fail(f"missing entry file: {SRC}")
    line = SRC.read_text(encoding="utf-8").strip()
    if not line:
        return fail("entry line is empty")
    if "\n" in line:
        return fail("entry must be a single line")
    if len(line) > MAX_CHARS:
        return fail(f"entry is {len(line)} characters, over the 120 limit")
    if Path("/output").exists() and os.access("/output", os.W_OK):
        out_dir = Path("/output")
    else:
        out_dir = HERE / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.txt"
    dest.write_text(line + "\n", encoding="utf-8")
    if dest.read_text(encoding="utf-8").strip() != line:
        return fail("written entry does not match the source line")
    # Byte-identity check: the written file must be exactly the source line
    # plus one newline, verified by sha256, not just by stripped text.
    expected = hashlib.sha256((line + "\n").encode("utf-8")).hexdigest()
    actual = hashlib.sha256(dest.read_bytes()).hexdigest()
    if actual != expected:
        return fail("written entry is not byte-identical to the source line")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
