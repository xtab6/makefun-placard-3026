#!/usr/bin/env python3
"""Placard from 3026: a single-sentence museum wall card for a 2026 phone charger.

Writes the placard text to <output>/entry.txt (default /output, overridable
with OUTPUT_DIR). Deterministic, stdlib only: no network, no randomness, no
clock dependence. The output directory itself is never removed; only its
contents are cleaned before the atomic write.
"""

import os
import shutil
import sys

ENTRY = (
    "Phone charger, 2026, copper wire in braided nylon with a USB-C tip: "
    "kept beside every bed in the land, it revived the glass slabs on which "
    "all work, courtship and argument depended, and was borrowed constantly "
    "and returned never."
)

MAX_CHARS = 280


def clean_output_dir(path):
    """Remove every entry inside path; path itself is left in place."""
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.islink(target) or os.path.isfile(target):
            os.unlink(target)
        elif os.path.isdir(target):
            shutil.rmtree(target)


def main():
    # The placard is one sentence: a single terminal full stop, no newline,
    # no leading/trailing whitespace, inside the 1-280 character gate.
    if len(ENTRY) < 1 or len(ENTRY) > MAX_CHARS:
        print("entry length %d outside 1-%d" % (len(ENTRY), MAX_CHARS),
              file=sys.stderr)
        return 1
    if ENTRY != ENTRY.strip() or "\n" in ENTRY or "\r" in ENTRY:
        print("entry must be a single line with no surrounding whitespace",
              file=sys.stderr)
        return 1
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in ENTRY):
        print("entry must not contain control characters", file=sys.stderr)
        return 1
    if ENTRY.count(".") != 1 or not ENTRY.endswith("."):
        print("entry must be exactly one sentence", file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    clean_output_dir(output_dir)

    data = ENTRY.encode("utf-8")
    tmp_path = os.path.join(output_dir, ".entry.txt.tmp")
    final_path = os.path.join(output_dir, "entry.txt")
    with open(tmp_path, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, final_path)

    # Read-back assert: what is on disk must be exactly the entry bytes.
    with open(final_path, "rb") as fh:
        on_disk = fh.read()
    if on_disk != data:
        print("read-back mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d characters)" % (final_path, len(ENTRY)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
