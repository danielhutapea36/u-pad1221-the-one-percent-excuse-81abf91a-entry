"""The One Percent Excuse — make.fun entry.

Writes exactly one line: the excuse a laptop gives as it dies at
one percent battery. The program is deterministic (stdlib only, no
network, no randomness, no clock): it writes a fixed literal to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``/output``) and reads the
file back to prove the bytes are what was intended.

The line (70 characters, gate 1-200):

    I put my last percent on red. It came up black, and so did the screen.

Angle: the laptop went to the roulette table with its last percent.
It bet on red, the ball came up black, and so did the screen. A
gambling joke told in the laptop's own first-person voice — no
charger, no save-your-work, no update gag.
"""

import os
import sys

LINE = "I put my last percent on red. It came up black, and so did the screen."

MIN_CHARS = 1
MAX_CHARS = 200


def validate(line):
    """Check the line against the competition gate and our own rules.

    Returns a list of problems; an empty list means the line is valid.
    """
    problems = []
    if not isinstance(line, str):
        return ["line is not a string"]
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        problems.append(
            "length %d is outside the %d-%d character gate"
            % (len(line), MIN_CHARS, MAX_CHARS)
        )
    if not line.strip():
        problems.append("line is only whitespace")
    if line != line.strip():
        problems.append("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        problems.append("line spans more than one line")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in line):
        problems.append("line contains control characters")
    if not any(ch.isalpha() for ch in line):
        problems.append("line contains no letters")
    if "  " in line:
        problems.append("line contains a double space")
    if len(line.encode("utf-8")) > MAX_CHARS:
        problems.append(
            "line is %d bytes in UTF-8, over the %d-byte budget"
            % (len(line.encode("utf-8")), MAX_CHARS)
        )
    return problems


def resolve_output_dir():
    """Return the directory the entry must be written to."""
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return out


def write_entry():
    """Validate the line, write it with no trailing newline, verify it."""
    problems = validate(LINE)
    if problems:
        raise ValueError("invalid entry line: " + "; ".join(problems))
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != LINE.encode("utf-8"):
        raise ValueError("read-back mismatch: entry.txt is not the line")
    return path


def main():
    try:
        path = write_entry()
    except (ValueError, OSError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(LINE), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
