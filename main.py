#!/usr/bin/env python3
"""Placard from 3026 -- a museum wall card for a 2026 microwave oven.

Writes one deadpan sentence to /output/entry.txt: the label a year-3026
gallery would print beside an ordinary 2026 household object, explaining
it straight-faced to future archaeologists.

Standard library only; no third-party imports, no network, no randomness.
The output is fully deterministic: the same sentence every run.
Before writing, the entry is validated (length in characters and in UTF-8
bytes, exactly one sentence, no stray whitespace-only content); after
writing, the file is read back and compared byte for byte.
"""

import os
import sys

ENTRY = (
    "Microwave oven, 2026: a metal box that heated yesterday's rice with "
    "invisible waves while its owner stood watching the plate turn, then "
    "beeped three times to announce that nothing had changed except the "
    "temperature."
)

MAX_CHARS = 280
# Gate is 1-280 characters; keep the UTF-8 byte length in the same order of
# magnitude so an encoding surprise can never slip a too-long entry past.
MAX_BYTES = 280 * 4


def main() -> int:
    text = ENTRY.strip()
    if not text:
        print(
            "error: entry text is empty (ENTRY is %r after stripping)"
            % ENTRY,
            file=sys.stderr,
        )
        return 1
    n_chars = len(text)
    n_bytes = len(text.encode("utf-8"))
    if n_chars > MAX_CHARS:
        print(
            "error: entry is %d characters, over the %d-character maximum"
            % (n_chars, MAX_CHARS),
            file=sys.stderr,
        )
        return 1
    if n_bytes > MAX_BYTES:
        print(
            "error: entry is %d UTF-8 bytes, over the %d-byte limit "
            "(%d characters)" % (n_bytes, MAX_BYTES, n_chars),
            file=sys.stderr,
        )
        return 1
    # Exactly one sentence: a single terminal period, no other sentence
    # terminators (! or ?) anywhere, and no interior period.
    bad = [c for c in ("!", "?") if c in text]
    if bad or text.count(".") != 1 or not text.endswith("."):
        print(
            "error: entry must be exactly one sentence ending in '.': "
            "found %d period(s), terminators %r, ends with %r"
            % (text.count("."), bad, text[-1:]),
            file=sys.stderr,
        )
        return 1
    out_dir = os.environ.get("OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    # Post-write verification: read the file back and compare it exactly.
    with open(path, "rb") as fh:
        written = fh.read()
    if written != text.encode("utf-8"):
        print(
            "error: verification failed: %s holds %d bytes, expected %d "
            "bytes for the entry" % (path, len(written), n_bytes),
            file=sys.stderr,
        )
        return 1
    print(
        "wrote %d characters (%d UTF-8 bytes) to %s"
        % (n_chars, n_bytes, path)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
